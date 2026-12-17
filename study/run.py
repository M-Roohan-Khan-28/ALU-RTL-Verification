"""Local SKY130 comparative experiment, WSL2. Always use a fresh destination."""
import hashlib,json,os,re,subprocess,sys,shutil,time
from pathlib import Path
here=Path(__file__).resolve().parent
root=Path(sys.argv[1]).resolve()
root.mkdir()
pdk=Path(os.environ['SKY130A']).resolve()
lib=pdk/'libs.ref/sky130_fd_sc_hd/lib'
corners=['tt_025C_1v80','ss_100C_1v60','ff_n40C_1v95']
libs={c:lib/('sky130_fd_sc_hd__'+c+'.lib') for c in corners}
tt=libs[corners[0]]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(ok,msg):
    if not ok: raise RuntimeError(str(msg))
logs=[]
def run(name,args,env=None,negative=False):
    t=time.monotonic()
    proc=subprocess.run(args,cwd=folder,env=dict(os.environ,**(env or {})),stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,timeout=90)
    (folder/(name+'.log')).write_bytes(proc.stdout)
    logs.append(dict(case=folder.name,name=name,args=list(map(str,args)),exit=proc.returncode,seconds=time.monotonic()-t))
    (root/'commands.json').write_text(json.dumps(logs,indent=2))
    s=proc.stdout.decode(errors='replace')
    need(proc.returncode==(1 if negative else 0),s[-750:])
    return s
folder=root
inputs={p.name:sha(p) for p in [(here.parent/'rtl' if x=='design.sv' else here)/x for x in ('design.sv','shared.sv','check.sv','timing.tcl','run.py')]+list(libs.values())}
need(inputs['design.sv']=='326336abda3260fbe79991f3e851ef2eb492f0d449704906b3fba56496c49c4f','source drift')
meta=dict(inputs=inputs,pdk=str(pdk),versions={})
for tool,flag in [('yosys','-V'),('sta','-version'),('iverilog','-V')]:
    meta['versions'][tool]=[shutil.which(tool),run(tool,[tool,flag]).splitlines()[0]]
(root/'inputs.json').write_text(json.dumps(meta,indent=2))
rows={}
for variant in ['original','barrel','both']:
    folder=root/variant
    folder.mkdir()
    src='read_verilog -sv design.sv' if variant=='original' else (
        'read_verilog -sv '+('-DSHARE_ADD ' if variant=='both' else '')+'shared.sv\nrename candidate alu')
    for f in ('design.sv','shared.sv','check.sv','timing.tcl'):
        shutil.copyfile((here.parent/'rtl' if f=='design.sv' else here)/f,folder/f)
    (folder/'map.ys').write_text(f"""{src}
synth -top alu -noabc
abc -liberty {tt}
clean
stat -liberty {tt}
write_verilog -noattr -noexpr mapped.v
""")
    synth=run('map',['yosys','-s','map.ys'])
    area=float(re.findall(r"Chip area for module .*?:\s+([\d.]+)",synth)[-1])
    cells=len(re.findall(r'^\s*sky130_fd_sc_hd__\w+\s+', (folder/'mapped.v').read_text(),re.M))
    need(cells>0 and area>0,'empty mapping')
    (folder/'proof.ys').write_text(f"""read_liberty -ignore_miss_func {tt}
read_verilog mapped.v
rename alu mapped
read_verilog -sv design.sv
proc
miter -equiv -flatten alu mapped compare
hierarchy -top compare
proc
flatten
opt
check -assert
sat -verify -prove trigger 0 -show-inputs -show-outputs
""")
    proof=run('proof',['yosys','-s','proof.ys'])
    need('SAT proof finished - no model found: SUCCESS!' in proof,'no proof')
    (folder/'sim.ys').write_text(f"""read_liberty -ignore_miss_func {tt}
read_verilog mapped.v
hierarchy -top alu
flatten
opt
write_verilog -noattr sim.v
""")
    run('sim_netlist',['yosys','-s','sim.ys'])
    run('compile',['iverilog','-g2012','-s','check','-o','test','sim.v','check.sv'])
    sim=run('exhaustive',['vvp','test'])
    need(sim.count('ALU_EXHAUSTIVE_PASS 524288')==1,'marker')
    if variant=='original':
        bad=(folder/'sim.v').read_text().replace('module alu(', 'module inner(')
        bad+='\nmodule alu(input [7:0] a,b,input [2:0] op,output [7:0] y,output carry,zero); wire flag; inner core(.zero(flag),.*); assign zero=~flag; endmodule\n'
        (folder/'fault.v').write_text(bad)
        run('compile_fault',['iverilog','-g2012','-s','check','-o','bad','fault.v','check.sv'])
        err=run('fault',['vvp','bad'],negative=True)
        need('MISMATCH op=0 a=0 b=0' in err,'fault missed')
    row=dict(area_um2=area,cells=cells,exhaustive=524288,formal='PASS',netlist_sha256=sha(folder/'mapped.v'),slack_ns={})
    for c,l in libs.items():
        t=run(c,['sta','-no_init','-exit','timing.tcl'],{'LIB':str(l)})
        need('PORTS 19 10' in t and 'Error:' not in t and 'Warning:' not in t and t.count('Startpoint:')==10,t[-600:])
        row['slack_ns'][c]=float(re.search(r'worst slack(?: max)?\s+(-?[\d.]+)',t)[1])
    rows[variant]=row
    print(variant,row,flush=True)
(root/'results.json').write_text(json.dumps(rows,indent=2))
