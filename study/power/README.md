# ALU mapping and routed block experiments

The two studies use [the merged ALU comparison](https://github.com/M-Roohan-Khan-28/ALU-RTL-Verification/tree/8fd70ec675ff91707d707e19340fd98dd2928243/study). The released RTL stays unchanged. The logic checks compare the result, carry and zero against the [independent arithmetic oracle](../check.sv) across all 524,288 input tuples.

## Xilinx 7-series logic

[Yosys 0.62 and Icarus 13](../xc7/evidence/results.json) mapped both variants using `synth_xilinx -family xc7 -noiopad -noclkbuf` and simulated the mapped primitives. Both simulations exited 0.

| Variant | LUT1–6 | CARRY4 | MUXF7 | MUXF8 | Tuples |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Original](../xc7/evidence/original-test.log) | 83 | 5 | 34 | 9 | 524,288 |
| [Compact](../xc7/evidence/compact-test.log) | 51 | 3 | 3 | 1 | 524,288 |

The shared adder and shifter use 32 fewer LUT primitives (38.6%). These are logical primitive counts before packing. Artix-7 is in this family. No part, board, pins, Vivado implementation, Fmax, bitstream or hardware measurement is implied.

## SKY130 HD block

This experiment adds supply routing and checks to the earlier signal-only layout. [Floorplan and grid](grid.tcl) use a 70 × 70 µm die, met1 rails, met4 and met5 straps, taps and fillers. The experiment assumes a 10 ns virtual clock, 1 ns input and output delays, 0.1 ns input transition and 0.02 pF output load. Each layout uses its own nominal OpenRCX extraction for all three Liberty corners.

| Netlist | TT 25°C 1.80 V | SS 100°C 1.60 V | FF −40°C 1.95 V | SS electrical findings |
| --- | ---: | ---: | ---: | ---: |
| [Original powered block](evidence/initial/results.json) | +4.2988 | −0.0614 | +5.6654 | [34](evidence/initial/elec.log) |
| [Three drivers resized](evidence/three/results.json) | +4.3160 | +0.7705 | +5.7717 | [14](evidence/three/ss_100C_1v60.log) |
| [Five drivers resized](evidence/balanced/results.json) | +4.5593 | +0.9756 | +5.8592 | [0](evidence/balanced/ss_100C_1v60.log) |

Numbers are worst maximum-delay slack in ns. Findings count pin rows in the max-slew and max-capacitance reports. The initial slow path ran from op[0] to zero. The first trial increased drive on instances 154, 182 and 313. On that rerouted layout, 295 and 190 still exceeded their limits. The final trial also increased those two drive strengths. Placement and routing changed between trials. The final wrapper requires nonnegative max slack and no reported electrical violations at each corner. Earlier trial completion means the checks ran, including the reported failures.

- [Logic](evidence/balanced/exhaustive.log) passed on the resized gate netlist. [Routing](evidence/balanced/route.log) reported zero final violations and connected VDD and VSS. The router skipped ten unsupported LEF58 enclosure entries.
- [Stream verification](evidence/balanced/stream.log) reopened the GDS and counted 162 functional instances, 44 taps and 341 fillers in total across 41 masters. [Extraction](evidence/balanced/extract.log) produced 181 nets. Timing logs show zero unannotated or partially annotated drivers.
- [KLayout DRC](evidence/balanced/drc.log) ran with FEOL, BEOL, off-grid and floating-metal checks explicitly enabled. The report contained 249 categories and zero items. Seal checks were off. An earlier default run with empty categories was excluded.
- [LVS](evidence/balanced/reference.log) compared extracted connectivity with a [31-port reference](schematic.py) derived from mapped Verilog and installed library SPICE. The first setup failed without conversion and scaling. Enabling both for this PDK yielded a match. [Changing one reference connection](evidence/balanced/wrong.log) on instance 313 from op[2] to VSS caused the required mismatch and exit 1. The final wrapper exited 0.

This is exploratory physical implementation. No approved interface budget, multi-RC signoff, hold closure, IR drop, EM, foundry signoff or silicon validation is claimed. Connectivity alone does not establish power integrity.

## Reproduce

From a clean Linux checkout with LF source files, use the [earlier tool environment](../README.md), Git with `--no-lazy-fetch`, KLayout 0.30.7 and Python with `klayout.db`. Set `SKY130A` to the installed sky130A directory at PDK revision `8afc8346a57fe1ab7934ba5a6056ea8b43078e71`. Use unused output paths without spaces. The 7-series step is independent of the PDK.

```sh
set -e
python3 -B study/xc7/run.py ../xc7-new
bash study/run.sh "$(pwd)/../alu-map-new"
python3 -B study/power/run.py ../alu-map-new/balanced/tuned/mapped.v ../powered-new --balance
```

The [driver](run.py) checks the input SHA-256 before applying instance-specific edits. Omitting the last flag selects the initial variant. Use `--strengthen` for the intermediate netlist. Use fresh output paths for each run. Earlier receipts preserve the runner versions and source line endings used at the time. The final driver normalizes the harness and timing script to LF.

[Report hashes](report-hashes.json) distinguish original local bytes from published evidence with private path prefixes replaced and whitespace normalized. The generated GDS, PDK, libraries and comparison databases remain local. Their recorded hashes identify this run. Regenerated timestamps may differ.
