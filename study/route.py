"""Run two bounded OpenROAD signal-only experiments on validated netlists."""
from pathlib import Path
import sys,os,json,hashlib,shutil,subprocess,re
src=Path(__file__).resolve().parent
base=src/sys.argv[1]
root=src/sys.argv[2]
root.mkdir()
p=(Path(os.environ['SKY130A'])/'libs.ref/sky130_fd_sc_hd')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
meta=json.loads((base/'results.json').read_bytes())
results={}
for name in sys.argv[3:] or ('original','both'):
    if name not in ('original','both','tuned'):raise ValueError(name)
    folder=root/name
    folder.mkdir()
    shutil.copyfile(src/'route.tcl',folder/'route.tcl')
    shutil.copyfile(base/name/'mapped.v',folder/'mapped.v')
    if sha(folder/'mapped.v')!=meta[name]['netlist_sha256']:raise ValueError('netlist drift')
    if name=='both':
        # Only four unreferenced helper wires and their all-X assignments.
        raw=(folder/'mapped.v').read_text()
        removed=[s for s in raw.splitlines() if '\\reverse$func$' in s]
        ids=re.findall(r'\\reverse\$func\$[^\s]+',raw)
        if len(ids)!=8 or len(set(ids))!=4 or len(removed)!=8:raise ValueError('unexpected helpers')
        for ident in set(ids):
            lines=[s.strip() for s in removed if ident in s]
            if len(lines)!=2 or not lines[0].startswith('wire [') or not lines[0].endswith(ident+' ;') or not re.fullmatch("assign "+re.escape(ident)+r"\s+= (?:32'hxxxxxxxx|8'hxx);",lines[1]):
                raise ValueError(lines)
        (folder/'unused.txt').write_text('\n'.join(removed))
        (folder/'mapped.v').write_text('\n'.join(s for s in raw.splitlines() if s not in removed)+'\n')
        for f in ('proof.ys','design.sv'):
            shutil.copyfile(base/name/f,folder/f)
        with (folder/'proof.log').open('xb') as log:
            subprocess.run(['yosys','-s','proof.ys'],cwd=folder,stdout=log,stderr=subprocess.STDOUT,timeout=60,check=True)
        if 'SAT proof finished - no model found: SUCCESS!' not in (folder/'proof.log').read_text():
            raise ValueError('proof missing')
    cmd=['openroad','-no_init','-no_splash','-threads','2','-exit','route.tcl']
    with (folder/'route.log').open('xb') as log:
        proc=subprocess.run(cmd,cwd=folder,stdout=log,stderr=subprocess.STDOUT,timeout=120,env=dict(os.environ,P=str(p)))
    text=(folder/'route.log').read_text()
    ok=proc.returncode==0 and 'ROUTER_VIOLATIONS 0\n' in text and 'SIGNAL_ROUTE_COMPLETE' in text and (folder/'routed.def').stat().st_size>0
    results[name]=dict(command=cmd,exit=proc.returncode,accepted=ok,hashes={f.name:sha(f) for f in folder.iterdir() if f.is_file()})
    (root/'receipt.json').write_text(json.dumps(results,indent=2))
    print(name,text[-570:],flush=True)
    if not ok:sys.exit(1)
