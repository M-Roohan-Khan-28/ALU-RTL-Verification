"""Isolated, virtual-pin Cyclone IV E fit. No programming or bitstream generation."""
from pathlib import Path
import subprocess,sys,json,os,hashlib,re
here=Path(__file__).resolve().parent
root=here/sys.argv[1]
root.mkdir()
logs=[]
binpath=Path('C:/MXR/Quartus/25.1/quartus/bin64')
for name,src,top,macro in [('original','design.sv','alu',''),('both','shared.sv','candidate','set_global_assignment -name VERILOG_MACRO "SHARE_ADD=1"')]:
    d=root/name
    d.mkdir()
    data=((here.parent/'rtl' if src=='design.sv' else here)/src).read_bytes()
    (d/src).write_bytes(data)
    (d/'trial.qpf').write_text('PROJECT_REVISION = "trial"\n')
    (d/'trial.qsf').write_text(f'''set_global_assignment -name FAMILY "Cyclone IV E"
set_global_assignment -name DEVICE EP4CE6E22C8
set_global_assignment -name TOP_LEVEL_ENTITY {top}
set_global_assignment -name SYSTEMVERILOG_FILE {src}
set_global_assignment -name SDC_FILE trial.sdc
set_global_assignment -name NUM_PARALLEL_PROCESSORS 2
set_global_assignment -name SEED 1
set_global_assignment -name PROJECT_OUTPUT_DIRECTORY output_files
{macro}
set_instance_assignment -name VIRTUAL_PIN ON -to a
set_instance_assignment -name VIRTUAL_PIN ON -to b
set_instance_assignment -name VIRTUAL_PIN ON -to op
set_instance_assignment -name VIRTUAL_PIN ON -to y
set_instance_assignment -name VIRTUAL_PIN ON -to carry
set_instance_assignment -name VIRTUAL_PIN ON -to zero
''')
    (d/'trial.sdc').write_text('''create_clock -name external -period 10.0
set_input_delay -max -clock external 1.0 [all_inputs]
set_output_delay -max -clock external 1.0 [all_outputs]
set_input_delay -min -clock external 0.0 [all_inputs]
set_output_delay -min -clock external 0.0 [all_outputs]
set_clock_uncertainty -setup -from [get_clocks external] -to [get_clocks external] 0.2
set_clock_uncertainty -hold -from [get_clocks external] -to [get_clocks external] 0.1
''')
    for step in ['map','fit','sta']:
        cmd=[str(binpath/('quartus_'+step+'.exe')),'trial']
        p=subprocess.run(cmd,cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                         env=dict(os.environ,TEMP=str(d),TMP=str(d)),timeout=150)
        (d/(step+'.log')).write_bytes(p.stdout)
        msg=p.stdout.decode(errors='replace')
        ok=p.returncode==0 and 'was successful' in msg and not re.search(r'^\s*(?:Error|Critical Warning)',msg,re.M)
        if step=='fit':
            ok=ok and bool(re.search(r'Total virtual pins\s*:\s*29\b',(d/'output_files/trial.fit.summary').read_text()))
        logs.append(dict(cmd=cmd,variant=name,source_sha256=hashlib.sha256(data).hexdigest(),exit=p.returncode,accepted=ok))
        (root/'commands.json').write_text(json.dumps(logs,indent=2))
        print(name,step,p.returncode,ok,flush=True)
        if not ok:
            print(msg[-1450:])
            sys.exit(1)
