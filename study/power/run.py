"""SKY130 HD block experiment. All generated layout and library data stay local."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

here=Path(__file__).resolve().parent
root=Path(os.environ['SKY130A']).resolve()
lib=root/'libs.ref/sky130_fd_sc_hd'
kl=root/'libs.tech/klayout'
out=Path(sys.argv[2]).resolve()
out.mkdir()
mapped=Path(sys.argv[1]).resolve()
corners=['tt_025C_1v80','ss_100C_1v60','ff_n40C_1v95']
libraries=[lib/'lib'/('sky130_fd_sc_hd__'+x+'.lib') for x in corners]
deck=kl/'drc/sky130A_mr.drc'
lvs=kl/'lvs/sky130.lvs'
report=dict(status='INCOMPLETE',commands=[],hashes={},timing_ns={})


def require(cond,msg):
    if not cond:
        raise ValueError(msg)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run(name,args,negative=False,**env):
    args=list(map(str,args))
    with (out/(name+'.log')).open('xb') as log:
        p=subprocess.run(args,cwd=out,stdout=log,stderr=subprocess.STDOUT,timeout=120,
                         env={**os.environ,'P':str(lib),**env})
    report['commands'].append(dict(name=name,args=[a.replace(str(root),'$SKY130A') for a in args],exit=p.returncode))
    require(p.returncode==(1 if negative else 0),name+' exit')
    return (out/(name+'.log')).read_text(errors='replace')


def layout(label,rule,options,negative=False):
    args=['klayout','-b','-r',rule,'-rd','input=block.gds','-rd','top_cell=alu']
    for k,v in options.items():
        args.extend(['-rd',k+'='+v])
    return run(label,args,negative)


try:
    require(sha(mapped)=='f196faa8f8376c10b0aeff00ee44b37ed67147c8732622652102aa2bc74efa95','netlist')
    for f in [here/'grid.tcl',here/'stream.py',here/'schematic.py',here/'run.py',here.parent/'timing.tcl',
              lib/'techlef/sky130_fd_sc_hd__nom.tlef',lib/'lef/sky130_fd_sc_hd.lef',
              lib/'gds/sky130_fd_sc_hd.gds',lib/'spice/sky130_fd_sc_hd.spice',
              kl/'tech/sky130A.map',deck,lvs,*libraries,root/'libs.tech/openlane/rules.openrcx.sky130A.nom.magic']:
        report['hashes'][f.name]=sha(f)
    for f in ('stream.py','grid.tcl','schematic.py'):
        (out/f).write_bytes((here/f).read_bytes())
    require(sys.argv[3:] in ([], ['--strengthen'], ['--balance']), 'arguments')
    source=mapped.read_bytes()
    if sys.argv[3:]:
        sizes=[('nand3b',154,4),('nor2',182,2),('nor4',313,2)]
        if sys.argv[3]=='--balance':
            sizes.extend([('nor2',190,2),('o31ai',295,2)])
        for cell,instance,strength in sizes:
            old=f'{cell}_1 _{instance}_ ('.encode()
            require(source.count(old)==1,cell)
            source=source.replace(old,f'{cell}_{strength} _{instance}_ ('.encode())
    (out/'mapped.v').write_bytes(source)
    report['input_sha256']=sha(mapped)
    report['variant']=sys.argv[3] if len(sys.argv)>3 else 'baseline'
    for f in ('check.sv','timing.tcl'):
        (out/f).write_bytes((here.parent/f).read_bytes().replace(b'\r\n',b'\n'))
        report['hashes'][f]=sha(out/f)
    (out/'sim.ys').write_text(f"""read_liberty -ignore_miss_func {libraries[0]}
read_verilog mapped.v
hierarchy -top alu
flatten
opt
write_verilog -noattr sim.v
""")
    run('logic',['yosys','-s','sim.ys'])
    run('compile',['iverilog','-g2012','-s','check','-o','test','sim.v','check.sv'])
    require(run('exhaustive',['vvp','test']).count('ALU_EXHAUSTIVE_PASS 524288')==1,'functional check')
    report['exhaustive']=524288
    for tool,flag in [('openroad','-version'),('sta','-version'),('klayout','-v')]:
        report[tool]=run(tool,[tool,flag]).strip()
    road=['openroad','-no_init','-no_splash','-threads','2','-exit']
    route=run('route',road+['grid.tcl'])
    for marker in ('ROUTER_VIOLATIONS 0\n','All shapes on net VDD are connected.',
                   'All shapes on net VSS are connected.','POWER_ROUTE_COMPLETE'):
        require(marker in route,marker)
    require((out/'violations.rpt').stat().st_size==0,'router findings')
    report['skipped_enclosures']=route.count('LEF58_ENCLOSURE with no CUTCLASS')
    report['taps']=int(re.search(r'Inserted (\d+) tapcells',route)[1])
    report['fillers']=int(re.search(r'Placed (\d+) filler instances',route)[1])
    (out/'extract.tcl').write_text('read_db powered.odb\nextract_parasitics -ext_model_file $::env(P)/../../libs.tech/openlane/rules.openrcx.sky130A.nom.magic\nwrite_spef block.spef\nexit\n')
    run('extract',road+['extract.tcl'])
    report['nets']=(out/'block.spef').read_text().count('*D_NET ')
    require(report['nets']>100,'SPEF inventory')
    tcl=(out/'timing.tcl').read_text().replace('link_design alu','link_design alu\nread_spef block.spef\nreport_parasitic_annotation -report_unannotated')
    require(tcl.count('\nexit')==1,'timing script')
    (out/'post.tcl').write_text(tcl.replace('\nexit','\nputs ELECTRICAL\nreport_check_types -max_capacitance -max_slew -violators\nexit'))
    report['electrical_violations']={}
    for c,tt in zip(corners,libraries):
        log=run(c,['sta','-no_init','-exit','post.tcl'],LIB=str(tt))
        require('Warning:' not in log and 'Error:' not in log and log.count('Startpoint:')==10
                and 'Found 0 unannotated drivers.' in log and 'Found 0 partially unannotated drivers.' in log,
                'annotation '+c)
        report['timing_ns'][c]=float(re.search(r'worst slack(?: max)?\s+(-?[\d.]+)',log)[1])
        report['electrical_violations'][c]=log.split('ELECTRICAL\n',1)[1].count('(VIOLATED)')
    stream=run('stream',['python3','-B','stream.py'])
    require('STREAM_CHECKED' in stream,'stream')
    report['instances'],report['masters']=map(int,re.search(r'COMPONENTS (\d+) MASTERS (\d+)',stream).groups())
    drc=layout('drc',deck,dict(report='block.lyrdb',feol='true',beol='true',offgrid='true',
                               floating_met='true',seal='false'))
    for flag in ['feol','beol','offgrid','floating_met']:
        require(flag+': true' in drc,flag)
    xml=ET.parse(out/'block.lyrdb')
    report['categories']=len(xml.findall('./categories/category'))
    report['markers']=len(xml.findall('.//item'))
    require(xml.findtext('top-cell')=='alu' and report['categories']>=240 and report['markers']==0,'DRC')
    require('LOGIC_CELLS 162 PORTS 31' in run('schematic',['python3','-B','schematic.py']),'reference')
    options=dict(thr='2',run_mode='deep',top_lvl_pins='true',schematic_simplify='true',simplify='true',
                 combine='true',lvs_sub='VSS',convert_subckts='true',scale='true')
    for case in ['reference','wrong']:
        wrong=case=='wrong'
        if wrong:
            text=(out/'reference.spice').read_text()
            require(text.count('X_313_ op[2] ')==1,'negative site')
            (out/'wrong.spice').write_text(text.replace('X_313_ op[2] ','X_313_ VSS '))
        log=layout(case,lvs,dict(options,report=case+'.lvsdb',schematic=case+'.spice',
                                 target_netlist=case+'.cir'),wrong)
        require('Convert subcircuits: true' in log and 'device_scaling: true' in log,'device configuration')
        if wrong:
            require("ERROR : Netlists don't match" in log and 'Netlists match.' not in log,'negative LVS')
        else:
            require('Congratulations! Netlists match.' in log and ' X(alu ALU 1\n' in
                    (out/'reference.lvsdb').read_text(),'positive LVS')
    for name in ('mapped.v','powered.def','block.spef','block.gds','block.lyrdb','reference.spice',
                 'reference.lvsdb','wrong.spice','wrong.lvsdb'):
        report['hashes'][name]=sha(out/name)
    if report['variant']=='--balance':
        require(min(report['timing_ns'].values())>=0 and not any(report['electrical_violations'].values()),
                'negative max slack or electrical violations')
    report['status']='BLOCK_CHECKS_COMPLETE'
    print(report['timing_ns'],report['categories'],report['markers'],report['status'])
finally:
    (out/'results.json').write_text(json.dumps(report,indent=2)+'\n')
