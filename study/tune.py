"""Size the zero path, sum drivers and carry chain. Check connectivity and function."""
from pathlib import Path
import sys,shutil,subprocess,hashlib,json,re,os
here=Path(__file__).resolve().parent
base=here/sys.argv[1]/'both'
root=here/sys.argv[2]
out=root/'tuned'
out.mkdir(parents=True)
lib=(Path(os.environ['SKY130A'])/'libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if sha(base/'mapped.v')!=json.loads((base.parent/'receipt.json').read_text())['both']['hashes']['mapped.v']:raise ValueError('input')
text=(base/'mapped.v').read_text()
for gate,num in [('nor4',311),('or3',309),('or3',310),('o21ai',263),('o21ai',294),
                 ('maj3',222),('maj3',238),('maj3',249)]:
    drive=0 if gate=='o21ai' else 1
    token=f'sky130_fd_sc_hd__{gate}_{drive} _{num}_'
    if text.count(token)!=1:raise ValueError(token)
    text=text.replace(token,token.replace(f'_{drive} ','_2 '))
(out/'mapped.v').write_text(text)
for name in ('proof.ys','design.sv'):shutil.copyfile(base/name,out/name)
shutil.copyfile(here/'check.sv',out/'check.sv')
(out/'sim.ys').write_text(f"""read_liberty -ignore_miss_func {lib}
read_verilog mapped.v
hierarchy -top alu
stat -liberty {lib} alu
flatten
opt
write_verilog -noattr sim.v
""")
runs=[]
def run(name,*args):
    r=subprocess.run(args,cwd=out,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=90)
    (out/(name+'.log')).write_bytes(r.stdout)
    runs.append(dict(command=args,exit=r.returncode))
    (root/'commands.json').write_text(json.dumps(runs,indent=2))
    r.check_returncode()
    return r.stdout.decode()
if 'SAT proof finished - no model found: SUCCESS!' not in run('proof','yosys','-s','proof.ys'):raise ValueError('proof')
s=run('sim_netlist','yosys','-s','sim.ys')
area=float(re.findall(r'Chip area for module .*?:\s+([\d.]+)',s)[-1])
run('compile','iverilog','-g2012','-s','check','-o','test','sim.v','check.sv')
if run('exhaustive','vvp','test').count('ALU_EXHAUSTIVE_PASS 524288')!=1:raise ValueError('sim')
results={'tuned':dict(area_um2=area,formal='PASS',exhaustive=524288,netlist_sha256=sha(out/'mapped.v'))}
(root/'results.json').write_text(json.dumps(results,indent=2))
print(results)
