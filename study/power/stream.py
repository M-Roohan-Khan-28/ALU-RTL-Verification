"""Merge placed DEF and the installed library into a private, local GDS."""
from pathlib import Path
import os
import re
import klayout.db as db

root=Path(os.environ['SKY130A'])
lib=root/'libs.ref/sky130_fd_sc_hd'
tech=root/'libs.tech/klayout/tech'
opts=db.LoadLayoutOptions()
cfg=opts.lefdef_config
cfg.lef_files=[str(lib/'techlef/sky130_fd_sc_hd__nom.tlef'),str(lib/'lef/sky130_fd_sc_hd.lef')]
cfg.map_file=str(tech/'sky130A.map')
cfg.dbu=0.001
cfg.produce_cell_outlines=False
cfg.produce_obstructions=False
cfg.produce_blockages=False
cfg.produce_labels=True
opts.lefdef_config=cfg
design=db.Layout()
design.read('powered.def',opts)
library=db.Layout()
library.read(str(lib/'gds/sky130_fd_sc_hd.gds'))
top=design.cell('alu')
if top is None or design.dbu!=library.dbu:
    raise ValueError('top or database unit mismatch')
expected=int(re.search(r'^COMPONENTS (\d+) ;',Path('powered.def').read_text(),re.M)[1])
cells=[i.cell.name for i in top.each_inst() if i.cell.name.startswith('sky130_fd_sc_hd__')]
if len(cells)!=expected:
    raise ValueError(('component mismatch',len(cells),expected))
for name in sorted(set(cells)):
    src=library.cell(name)
    if src is None or src.bbox().empty():
        raise ValueError(name)
    dest=design.cell(name)
    dest.clear()
    dest.copy_tree(src)
print('COMPONENTS',len(cells),'MASTERS',len(set(cells)))
top.write('block.gds')
check=db.Layout()
check.read('block.gds')
if check.top_cell().name!='alu':
    raise ValueError('GDS hierarchy')
if sum(1 for i in check.top_cell().each_inst() if i.cell.name.startswith('sky130_fd_sc_hd__')) != expected:
    raise ValueError('GDS instances')
for layer in range(68,73):
    count=check.top_cell().shapes(check.layer(layer,20)).size()
    print('TOP_METAL',layer,count)
    if count==0:
        raise ValueError('missing routed metal')
print('STREAM_CHECKED')
