# 8-Bit ALU RTL and Verification

[Xilinx 7-series mapping and powered SKY130 block](study/power/README.md) adds post-synthesis checks, power-grid connectivity, extracted timing and a local layout comparison with a deliberate mismatch control.

[ALU implementation study](study/README.md) compares SKY130 signal routing and timing with a separate Cyclone IV E virtual-pin fit.

## Separate deterministic UVM/SVA adapter

## Accepted merged-source closeout - 6 December 2026

The [new accepted report](https://github.com/M-Roohan-Khan-28/AMBA-Protocol-Verification/blob/e10def0f50639aca1534bd2f7220fd58ac73ba13/reports/alu-owned-merged-2026-12-06/SUMMARY.md) records fresh detached AMBA
`ea923ec7984a1bcf3936c2317245de5191f4392e`, merged through [AMBA PR #24](https://github.com/M-Roohan-Khan-28/AMBA-Protocol-Verification/pull/24).
Separate executor **32/32** and ALU integration **21/21** controls passed,
then the complete preserved **26/26** semantic inventory passed with actual
aggregate, worker, controller and outer exits **0**. All 28 environment and
four DUT input hashes matched, and retained-process completion was confirmed.
The DUT stays locked to `d87cb160e86f50f74b2836d247d3384e0c03fdba`.

Actual results: **79/79** predicate fixtures; five negative/five legal SVA
controls; UVM **18 / 482 / 524,288** vectors and **54 / 1,446 / 1,572,864**
comparisons; **11/11** exact expected-fault detections with child-wrapper exit
1 and passing parent controls. Portable: **1,380 checks**; separate exhaustive
**524,288 tuples, 254 directed vectors, 1,792 identities, 1,579,002 comparisons**.
These are distinct counts, not functional coverage. [Tested serial reproduction](https://github.com/M-Roohan-Khan-28/AMBA-Protocol-Verification/blob/e10def0f50639aca1534bd2f7220fd58ac73ba13/reports/alu-owned-merged-2026-12-06/REPRODUCE.md)
and [actual VCD-derived figures](https://github.com/M-Roohan-Khan-28/AMBA-Protocol-Verification/blob/e10def0f50639aca1534bd2f7220fd58ac73ba13/reports/alu-owned-merged-2026-12-06/raw/figures/MANIFEST.json)
include exact commands, seed `0x28A6BEEF`, tools, raw logs and byte provenance.

This qualified ALU-specific execution arrangement supersedes the old recovery
approach while preserving its failed reports and native/optimizer evidence.
It does not establish historical USB/native failure causes or general lifecycle
repeatability. Functional coverage, constrained randomization and the original
advanced ALU/APB environments remain **NOT RUN**. WIDTH=8 known-input scope;
other widths, X/Z behavior, coverage closure, synthesis, timing, FPGA and hardware
remain unverified. No RTL, source provenance, licences or attribution changed.

### Historical November closeout (preserved failure)

The [ALU UVM/SVA adapter guide](docs/DETERMINISTIC_ALU_UVM.md) describes the
separate AMBA environment against the unchanged executable DUT lock.
[AMBA implementation PR #20](https://github.com/M-Roohan-Khan-28/AMBA-Protocol-Verification/pull/20) merged normally at `b91fbc60d3a37d89a071aa0fe9d0199f1a08a51c`;
[ALU adapter documentation PR #4](https://github.com/M-Roohan-Khan-28/ALU-RTL-Verification/pull/4) merged at `20b9734b6e04c3cd979609426cd65358eb3f2c3e`.

**The 29 November merged-source attempt remains historically BLOCKED.**
The [separate attempted-run report](https://github.com/M-Roohan-Khan-28/AMBA-Protocol-Verification/blob/6b79f04da54daa9d7c7c14bbda4da33d8030312d/reports/alu-uvm-merged-2026-11-29/SUMMARY.md) classifies the 26 required
substeps as **11 PASS, 4 FAIL, 1 ABORTED / NOT COMPLETED, and 10 NOT RUN**.
The preserved partial JSON has `aggregate_exit_code=1`, `milestone_pass=false`
and no `finished_utc`; it is not a finalized successful aggregate. The actual
outer-wrapper exit was **4294967295** after the controlled stop.
The smoke process exceeded its bound and timeout
cleanup also timed out; a later launch waited on a stale optimizer lock.
These observations do not establish an RTL defect or a licence failure.
All 12 execution-input hashes still match the reviewed implementation.
No production RTL or shared runner was changed to obtain a different result.
No completed current UVM vector/comparison totals or qualified fault results
are claimed.

The [separate selected portable gate](https://github.com/M-Roohan-Khan-28/AMBA-Protocol-Verification/blob/6b79f04da54daa9d7c7c14bbda4da33d8030312d/reports/alu-uvm-merged-2026-11-29/standalone-independent/selected-runner-results.json) executed once and passed:
**1,380 portable checks**; **524,288 exhaustive tuples**, **254 directed vectors**,
**1,792 identity vectors**, and **1,579,002 comparisons**. Its one selected
substep passed with selected aggregate and actual outer-wrapper exits **0/0**,
both simulator exits **0**, and `milestone_pass=false`. This standalone result
does not supply completion credit to the interrupted 26-substep aggregate.

The [preserved review-stage report](https://github.com/M-Roohan-Khan-28/AMBA-Protocol-Verification/blob/89c8fc3ccfd788e10c97acc1ea85727ee426c5ed/reports/alu-uvm-2026-11-29/SUMMARY.md) remains **26/26 PASS**
at `7dd69692af6f408e07908e44717c916fc1236717`. That earlier executed result is historical evidence;
it is not relabelled as a successful merged-source regression.
The executable DUT remains locked to `d87cb160e86f50f74b2836d247d3384e0c03fdba`.

These results do not replace the preserved standalone results below or execute
the original randomized bench. Functional coverage, constrained randomization and the original advanced
ALU/APB environments remain **NOT RUN**. This is bounded WIDTH=8 known-input
simulation; other widths, X/Z-input verification, coverage closure, synthesis,
timing, FPGA and hardware results are not claimed.


**SystemVerilog · Eight operations · Directed simulation**

An 8-bit combinational arithmetic and logic unit with eight opcodes, result, carry, and zero outputs. The standalone project includes a deterministic self-checking testbench, an independent expected-result model, and reproducible ModelSim scripts.

The preserved portable regression passed **1,380 checks**. A new exhaustive
WIDTH=8 run passed **524,288 two-state operand/opcode tuples** and
**1,579,002 independent output comparisons**; see the [new results](docs/RESULTS.md).
The original constrained-random environment is retained separately and
requires a compatible verification licence. See [portable validation](docs/portable_validation.md)
for that earlier tested configuration and scope.

The original design, testbench, and historical evidence are preserved from the HDL collection. [Original source documentation](SOURCE_README.md) and the provenance section below identify that baseline.

## Run

From the repository root, with Python 3.9+ and compatible ModelSim/Questa
executables available, run the complete portable and exhaustive suite into a
new output directory:

```powershell
$env:MODELSIM_BIN = 'C:\intelFPGA\20.1\modelsim_ase\win32aloem'
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/run_regression.ps1 -OutputDir C:\short\alu-exhaustive-unique -CaptureWave
```

The new runner uses isolated compilation/output, rejects existing output
directories, checks exact result markers and simulator diagnostics, and has
120-second subprocess timeouts. The older `sim/run.sh` and
`scripts/run_portable.ps1` remain as historical entry points; their separate
status is documented below. Check the [retained validation report](source-docs/VALIDATION.md)
for extraction-time evidence.

### Portable deterministic regression

With `vlib`, `vlog`, and `vsim` on PATH, run from the repository root:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/run_portable.ps1
```

This compiles only the unchanged RTL and [plain testbench](tb/tb_portable.sv), writing fresh output to the ignored `portable-results/` directory. It checks all eight implemented 8-bit operations using fixed examples, boundary vectors and an independent integer-based expected-result model. The ALU has no reset port, so reset behavior is not applicable. See [portable validation](docs/portable_validation.md) and its [fresh logs](reports/portable-2026-11-05/). The original constrained-random testbench and its licence limitation remain as they were; the portable checks are not equivalent coverage.

## Verification status

The original `reports/compile.log` and `reports/simulation.log` are historical
evidence copied from the source repository. New [raw passing logs and JSON](reports/technical-completion-2026-11-07/passing/)
at tested source `d2cb521cd367cb1b3ce6038459a9415546783e9c` show
1,380 portable checks plus 524,288 exhaustive tuples, 254 directed vectors,
1,792 identity vectors and 1,579,002 individual output comparisons, all
wrapper exit 0 under ModelSim Intel FPGA Starter Edition 2020.1. A
[disposable carry fault](reports/technical-completion-2026-11-07/carry-fault/)
passed the old portable test but caused the new oracle to fatal and the wrapper
to exit 1. The original RTL was unchanged.

The [measured 14-vector waveform](reports/technical-completion-2026-11-07/passing/alu-directed.svg)
was rendered from the [actual VCD](reports/technical-completion-2026-11-07/passing/alu-directed.vcd),
with [timebase and hash metadata](reports/technical-completion-2026-11-07/passing/alu-directed.json).
It is a short directed capture, not a trace of all exhaustive tuples. The
[bounded specification](docs/SPECIFICATION.md) and [verification plan](docs/verification_plan.md)
give opcode and test details.

The original constrained-random suite remains licence-blocked and NOT RUN.
Those historical Starter probes did not execute randomization, covergroups,
SVA, or UVM. The separate adapter guide above records the newer qualified
deterministic UVM/SVA configuration; it does not rerun the original bench. Passing tuples are not code/functional coverage closure, and other
parameter widths, X/Z behavior, synthesis, timing, FPGA and hardware are not
established.

## Provenance and changes

Source commit: `df8d6f66898a08df75cd2071ddac7bbba9ba9b16`. Source path: `projects/alu`.

[SOURCE_PROVENANCE.json](SOURCE_PROVENANCE.json) records checksums of every original file. `SOURCE_README.md` is the unchanged original README. No RTL or testbench functionality was changed during extraction. Source history remains available in the original repository; this is a snapshot, not a rewrite of its authorship.

## Next engineering work

The next separate milestone is licensed advanced verification and measured
coverage, followed by target-specific implementation evidence if needed.
