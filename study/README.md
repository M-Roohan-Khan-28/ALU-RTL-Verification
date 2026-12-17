# Trading area for timing in an 8-bit ALU

The balanced implementation used **4.09% less standard-cell area** than the original and gained **116.2 ps of slow-corner margin** in a fixed 70 × 70 µm test floorplan. The smallest implementation left only 124 ps of margin. The [original RTL](../rtl/design.sv) remains the release default.

| Original · 197 cells | Balanced · 162 cells |
| --- | --- |
| ![Original routed signals](evidence/original.svg) | ![Balanced routed signals](evidence/balanced.svg) |

The figures show signal centre lines from the two routed DEF files. Blue, gold and pink represent metal layers 1, 2 and 3. Cell geometry, vias and power delivery are omitted.

## Design and evidence

[Shared RTL](shared.sv) reuses a left shifter by reversing the operand and result for right shifts. Defining `SHARE_ADD` also shares the carry chain for addition and subtraction. Carry is asserted only on ADD overflow. [The sizing step](tune.py) strengthens eight cells along the result and zero paths. Routing also changed with placement, so the slack gain cannot be assigned to one cell.

| SKY130 HD | Area µm² | TT slack ns | SS slack ns | FF slack ns |
| --- | ---: | ---: | ---: | ---: |
| Original | 1163.6160 | 4.1798 | 0.4305 | 5.6056 |
| Shared shifter only | 1163.6160 | — | — | — |
| Compact shared arithmetic and shift | 1096.0512 | 4.1832 | 0.1240 | 5.6959 |
| Balanced sizing | 1116.0704 | 4.5772 | 0.5467 | 5.8686 |

All four binary mappings passed SAT equivalence to WIDTH=8 and [524,288 independent checks each](check.sv) over functional Liberty netlists. A disposable inverted zero flag [failed on the first vector](evidence/map/original/fault.log) with child exit 1. Both top-level flows exited 0. The intermediate shifter-only mapping stopped after pre-route analysis by design.

[Map results](evidence/map/results.json) · [Proof](evidence/size/tuned/proof.log) · [Exhaustive log](evidence/size/tuned/exhaustive.log) · [Sizing](evidence/size/results.json) · [Original and compact extraction](evidence/extract/results.json) · [Balanced extraction](evidence/final/results.json) · [Slow path](evidence/final/tuned/ss_100C_1v60.log)

Each max-delay check used a virtual 10 ns budget with 1 ns reserved at each interface, 0.1 ns transition and 0.02 pF load. All use nominal OpenRCX parasitics with TT 25°C 1.80 V, SS 100°C 1.60 V or FF −40°C 1.95 V. No internal clock, ASIC hold signoff, power grid, DRC/LVS signoff or hardware result is claimed. [OpenROAD](evidence/balanced/tuned/route.log) reported zero final routing violations within its implemented rules and warned that some LEF58 enclosure rules were skipped.

## Separate FPGA comparison

Quartus 25.1 Lite fitted EP4CE6E22C8 with 29 virtual pins and seed 1. The compact RTL saved nine logic elements but reduced setup margin by 203 ps. ASIC drive sizing is specific to SKY130.

| RTL | Logic elements | Worst setup ns | Worst hold ns |
| --- | ---: | ---: | ---: |
| [Original](evidence/fpga/original/output_files/trial.sta.summary) | 114 | 0.620 | 0.793 |
| [Compact](evidence/fpga/both/output_files/trial.sta.summary) | 105 | 0.417 | 0.532 |

[Constraints](evidence/fpga/both/trial.sdc) · [Original fit](evidence/fpga/original/output_files/trial.fit.summary) · [Compact fit](evidence/fpga/both/output_files/trial.fit.summary). These are virtual-pin comparisons only.

## Reproduction

From the repository root using a full checkout with unchanged file bytes, point `SKY130A` at the installed sky130A directory (PDK revision `8afc8346a57fe1ab7934ba5a6056ea8b43078e71`). Use a new absolute output folder without spaces. Tested with Python 3, Yosys 0.62, Icarus 13 development, OpenROAD dcf36133a369abc8f3c5e5738cd4d82e4903c0e0 and OpenSTA 2.7.0.

```sh
bash study/run.sh "$PWD/../alu-study-new"
```

For Windows Quartus, check the local executable directory in [fpga.py](fpga.py) before running `python -B study/fpga.py fpga-new`. The FPGA output is relative to the study directory.

The [input hashes](evidence/map/inputs.json) identify this run. [Artifact manifest](manifest.json) distinguishes saved artifact hashes from published bytes with local PDK prefixes replaced by `$PDK_ROOT` and normalized text endings. For SVGs the input is the DEF. Raw machine-specific build directories are excluded.

Earlier local work exposed a false miter failure before lowering processes, two rejected FPGA constraint attempts and a routing failure on an empty ground net. The published flow lowers processes first, specifies both clock transfers and removes only the four checked unused X-valued function temporaries before a new proof. Sizing depends on exact mapped instance names and fails on drift. No established verification result, source lock or licence was changed.
