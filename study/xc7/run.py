"""Generic Xilinx 7-series synthesis and post-synthesis logic checks, no pins."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

here = Path(__file__).resolve().parent.parent
out = Path(sys.argv[1]).resolve()
out.mkdir()
report = {'status':'INCOMPLETE', 'commands':[], 'variants':{}}


def require(test, msg):
    if not test:
        raise ValueError(msg)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run(name, args):
    p = subprocess.run(args,cwd=out,capture_output=True,timeout=120)
    (out/(name+'.log')).write_bytes(p.stdout+p.stderr)
    report['commands'].append(dict(command=args,exit=p.returncode))
    require(p.returncode==0, name)
    return (p.stdout+p.stderr).decode()


try:
    report['yosys'] = run('yosys',['yosys','-V']).strip()
    report['iverilog'] = run('iverilog',['iverilog','-V']).splitlines()[0]
    sim = Path(run('datdir',['yosys-config','--datdir']).strip())/'xilinx/cells_sim.v'
    (out/'cells_sim.v').write_bytes(sim.read_bytes())
    report['source'] = '8fd70ec675ff91707d707e19340fd98dd2928243'
    files = []
    for rel in ('rtl/design.sv','study/shared.sv','study/check.sv'):
        f = out/Path(rel).name
        blob = subprocess.check_output(['git','--no-lazy-fetch','-C',here.parent,'show',
                                        report['source']+':'+rel],timeout=30)
        f.write_bytes(blob)
        files.append(f)
    require(sha(files[0])=='326336abda3260fbe79991f3e851ef2eb492f0d449704906b3fba56496c49c4f','input changed')
    report['inputs'] = {p.name:sha(p) for p in files+[sim,Path(__file__)]}
    for name, source in [('original','design.sv'),('compact','-DSHARE_ADD shared.sv')]:
        rename = '' if name=='original' else 'rename candidate alu'
        script = f"""read_verilog -sv {source}
{rename}
synth_xilinx -family xc7 -top alu -noiopad -noclkbuf
check -assert
tee -o {name}-stats.json stat -json
write_verilog -noattr -noexpr {name}.v
"""
        (out/(name+'.ys')).write_text(script)
        run(name+'-map',['yosys','-s',name+'.ys'])
        cells = json.loads((out/(name+'-stats.json')).read_text())['modules']['\\alu']['num_cells_by_type']
        require(cells and all(re.fullmatch(r'LUT[1-6]|MUXF[78]|CARRY4|INV', key) for key in cells),
                'unexpected cells '+str(cells))
        run(name+'-compile',['iverilog','-g2012','-s','check','-o',name,'cells_sim.v',name+'.v','check.sv'])
        text=run(name+'-test',['vvp',name])
        require(text.splitlines().count('ALU_EXHAUSTIVE_PASS 524288')==1 and 'FATAL' not in text,'functional failure')
        report['variants'][name]=dict(netlist=sha(out/(name+'.v')),cells=cells,checks=524288,
                                      luts=sum(n for k,n in cells.items() if k.startswith('LUT')))
        print(name,report['variants'][name],flush=True)
    report['status']='PASS'
finally:
    (out/'results.json').write_text(json.dumps(report,indent=2)+'\n')
