"""Construct an independent reference from the exact mapped logic, never the DEF."""
import os
from pathlib import Path
import re, hashlib

source=Path('mapped.v')
if hashlib.sha256(source.read_bytes()).hexdigest() not in (
        'f196faa8f8376c10b0aeff00ee44b37ed67147c8732622652102aa2bc74efa95',
        '0c4f966c34e5ac185615354b86bda7ca54a2a200c0563db2b74c4e81bd488f85',
        '6df6efa07ec663072d1780d4a0a58025cbd19afebcfcf4da48ff84626b0f1c6d'):
    raise ValueError('wrong ALU input')
models=(Path(os.environ['SKY130A'])/'libs.ref/sky130_fd_sc_hd/spice/sky130_fd_sc_hd.spice').read_text()
cells={match[1]:(match[2].split(),match[0]) for match in
       re.finditer(r'^\.subckt (\w+) ([^\n]+)\n.*?^\.ends[^\n]*',models,re.M|re.S|re.I)}
ports=['VDD','VSS','carry','zero']+[f'{s}[{i}]' for s in ('a','b','op','y') for i in range(3 if s=='op' else 8)]
used=set()
instances=[]
for cell,inst,pins in re.findall(r'^  (sky130_fd_sc_hd__\w+) (\w+) \((.*?)\);',source.read_text(),re.M|re.S):
    connections=dict(re.findall(r'\.(\w+)\(([^)]+)\)',pins))
    connections.update(VPWR='VDD',VPB='VDD',VGND='VSS',VNB='VSS')
    order,body=cells[cell]
    if set(order)!=set(connections):
        raise ValueError((cell,order,connections))
    used.add(cell)
    instances.append('X'+inst+' '+' '.join(connections[p] for p in order)+' '+cell)
if len(instances)!=162 or 'assign ' in source.read_text():
    raise ValueError('mapped input contract')
Path('reference.spice').write_text('* ALU\n'+'\n'.join(cells[name][1] for name in sorted(used))+
    '\n.subckt alu '+' '.join(ports)+'\n'+'\n'.join(instances)+'\n.ends alu\n.end\n')
print('LOGIC_CELLS',len(instances),'PORTS',len(ports))
