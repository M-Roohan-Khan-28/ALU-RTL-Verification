from pathlib import Path
import json,sys,re,shutil,os,hashlib,subprocess
here=Path(__file__).resolve().parent
root=here/sys.argv[1]
root.mkdir()
pdk=(Path(os.environ['SKY130A'])/'libs.ref/sky130_fd_sc_hd')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
exits=[]
def execute(command,tag):
    with (folder/(tag+'.log')).open('xb') as log:
        p=subprocess.run(command,cwd=folder,env=dict(os.environ,P=str(pdk),LIB=str(lib)),timeout=60,stdout=log,stderr=subprocess.STDOUT)
    exits.append(dict(case=name,step=tag,command=command,exit=p.returncode))
    (root/'commands.json').write_text(json.dumps(exits,indent=2))
    text=(folder/(tag+'.log')).read_text()
    if p.returncode or 'Error:' in text or '[ERROR' in text:raise RuntimeError(text[-800:])
    return text

rows={}
names=['tuned'] if len(sys.argv)==3 else ['original','both']
for name,d in zip(names,sys.argv[2:],strict=True):
    folder=root/name
    folder.mkdir()
    receipt=json.loads((here/d/'receipt.json').read_text())[name]
    if not receipt['accepted']:raise ValueError(name)
    for f in ('routed.odb','mapped.v'):
        shutil.copyfile(here/d/name/f,folder/f)
        if sha(folder/f)!=receipt['hashes'][f]:raise ValueError(f)
    shutil.copyfile(here/'rc.tcl',folder/'rc.tcl')
    lib=''
    result=execute(['openroad','-no_init','-no_splash','-threads','2','-exit','rc.tcl'],'extract')
    if 'RC_SAVED' not in result:raise ValueError(result[-600:])
    count=(folder/'routed.spef').read_text().count('*D_NET ')
    if count<100: raise ValueError(count)
    rows[name]=dict(spef_sha256=sha(folder/'routed.spef'),nets=count,slack_ns={})
    timing=(here/'timing.tcl').read_text().replace('link_design alu','link_design alu\nread_spef routed.spef\nreport_parasitic_annotation -report_unannotated')
    (folder/'post.tcl').write_text(timing)
    for corner in ('tt_025C_1v80','ss_100C_1v60','ff_n40C_1v95'):
        lib=pdk/'lib'/('sky130_fd_sc_hd__'+corner+'.lib')
        text=execute(['sta','-no_init','-exit','post.tcl'],corner)
        if ('Warning:' in text or text.count('Startpoint:')!=10 or 'PORTS 19 10' not in text
            or 'Found 0 unannotated drivers.' not in text or 'Found 0 partially unannotated drivers.' not in text):raise RuntimeError(text[:650])
        rows[name]['slack_ns'][corner]=float(re.search(r'worst slack(?: max)?\s+(-?[\d.]+)',text)[1])
    print(name,rows[name])
(root/'results.json').write_text(json.dumps(rows,indent=2))
