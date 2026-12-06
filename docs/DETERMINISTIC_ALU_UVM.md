# Separate deterministic WIDTH=8 UVM/SVA adapter

The ALU adapter is maintained in
[AMBA-Protocol-Verification](https://github.com/M-Roohan-Khan-28/AMBA-Protocol-Verification).
It consumes this repository at the full DUT revision
`d87cb160e86f50f74b2836d247d3384e0c03fdba`; it does not modify the RTL,
original class-based bench, portable tests, source provenance or historical
reports. This documentation change is separate from the DUT execution lock.

The adapter connects only public `a`, `b`, `op`, `y`, `carry`, and `zero`
ports at WIDTH=8. Verification sampling infrastructure is not a DUT clock,
reset or handshake. Deterministic sequences, an independent intent-associated
scoreboard, passive pin monitoring and sampled SVA check the implemented
known-input combinational contract. Every generated request must reconcile
with one applied, observed and checked vector. Intentionally repeated inputs
retain distinct observation identities.

The new UVM exhaustive enumeration and additional directed tests are reported
separately from this project's preserved portable/exhaustive gate. Test-only
fault controls qualify output, stimulus, observation and completion checking;
they do not alter production RTL. Short measured waveforms show actual pins,
with capture-byte hashes; no exhaustive waveform is produced.

Functional coverage, constrained randomization and the original advanced
ALU/APB environments remain **NOT RUN**. The prior Starter capability results
retain their historical meaning; a successful separately configured
deterministic UVM/SVA run does not execute the original randomized bench.
Other WIDTH values, X/Z input semantics, signed overflow flags, coverage
closure, synthesis, timing, FPGA and hardware are not claimed.

Licences, attribution, original source history and author notices remain as
recorded in this repository and the AMBA provenance guide. No vendor UVM
library is copied into either repository.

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

## Historical 29 November closeout status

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

The recorded aggregate command uses the actual merged environment:

```powershell
python -B scripts/run_alu_uvm.py --expected-env-sha b91fbc60d3a37d89a071aa0fe9d0199f1a08a51c --output D:\fresh-alu-closeout-output
```

This reproduces the attempted configuration; it is not a demonstrated passing
merged-source command. [The attempt/reproduction record](https://github.com/M-Roohan-Khan-28/AMBA-Protocol-Verification/blob/6b79f04da54daa9d7c7c14bbda4da33d8030312d/reports/alu-uvm-merged-2026-11-29/REPRODUCE.md) preserves
the actual invocation and remaining blocker. Resolve the simulator launch and
timeout-cleanup issue before a separately authorized retry, using fresh USB
paths and retaining every failed output. The full regression was not repeated.
The separately executed passing portable gate cannot complete the failed
aggregate. The new evidence/documentation change remains
for review; no newly created closeout PR merge is claimed.


## Preserved review-stage execution

The original [fresh-source report](https://github.com/M-Roohan-Khan-28/AMBA-Protocol-Verification/blob/89c8fc3ccfd788e10c97acc1ea85727ee426c5ed/reports/alu-uvm-2026-11-29/SUMMARY.md) records **26/26 required PASS**,
aggregate and actual outer-wrapper exits **0/0**, at environment
`7dd69692af6f408e07908e44717c916fc1236717`. Runner last-change revision remains
`89962551ce6c327b340c2fc1803c11985cbb5f95`; inventory is
`251dcced6508b56389b472ea144db6d9947817d0`.

- UVM: 524,288 exhaustive tuples / 1,572,864 comparisons; separately 482
  directed vectors / 1,446 comparisons and 18 smoke vectors / 54 comparisons.
- SVA: five precise negative and five matching legal controls; all executed
  17 samples and opcode antecedents. Synthetic runner fixtures: 79/79.
- Faults: all eleven qualified, each with child-wrapper exit 1 and simulator
  exit 0; no unrelated crash accepted. Unmodified smoke controls passed.
- The standalone gate in that historical run passed: 1,380 portable checks,
  524,288 tuples, 254 directed and 1,792 identity vectors / 1,579,002 comparisons.

These historical counts use separate units, not coverage percentages, and are
not outcomes of the blocked merged-source attempt. Questa 2025.2 /
QUESTA_UVM-1.2.3 and ModelSim 2020.1 are the recorded configurations; seed
682016495 / 0x28A6BEEF does not imply randomized stimulus.
[Original reproduction instructions](https://github.com/M-Roohan-Khan-28/AMBA-Protocol-Verification/blob/89c8fc3ccfd788e10c97acc1ea85727ee426c5ed/reports/alu-uvm-2026-11-29/REPRODUCE.md), raw logs,
input/mutation hashes, failed development attempts and measured figures remain
unchanged. The original implementation and adapter PRs merged; that historical closeout
remained blocked. The separately executed December result above is now accepted.
