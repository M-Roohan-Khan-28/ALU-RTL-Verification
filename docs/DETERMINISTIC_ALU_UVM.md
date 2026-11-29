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

## Executed review milestone

The [fresh-source report](https://github.com/M-Roohan-Khan-28/AMBA-Protocol-Verification/blob/89c8fc3ccfd788e10c97acc1ea85727ee426c5ed/reports/alu-uvm-2026-11-29/SUMMARY.md) records **26/26 required PASS**,
aggregate and actual outer-wrapper exits **0/0**, at environment
`7dd69692af6f408e07908e44717c916fc1236717`. Runner last-change revision is
`89962551ce6c327b340c2fc1803c11985cbb5f95`; inventory is
`251dcced6508b56389b472ea144db6d9947817d0`. DUT lock remains the source SHA above.

- UVM: 524,288 exhaustive tuples / 1,572,864 comparisons; separately 482
  directed vectors / 1,446 comparisons and 18 smoke vectors / 54 comparisons.
- SVA: five precise negative and five matching legal controls; all executed
  the required 17 samples and opcode antecedents. Synthetic runner fixtures: 79/79.
- Faults: all eleven qualified, each with child-wrapper exit 1 and simulator
  exit 0; no unrelated crash accepted. Unmodified smoke controls passed.
- Preserved standalone gate: 1,380 portable checks plus 524,288 tuples,
  254 directed and 1,792 identity vectors / 1,579,002 comparisons, exits 0.

These are separate count units, not coverage percentages. Questa 2025.2 /
QUESTA_UVM-1.2.3 ran the new environment; ModelSim 2020.1 ran the preserved gate.
Seed 682016495 / 0x28A6BEEF is recorded without randomized stimulus.
[Reproduce the locked aggregate](https://github.com/M-Roohan-Khan-28/AMBA-Protocol-Verification/blob/89c8fc3ccfd788e10c97acc1ea85727ee426c5ed/reports/alu-uvm-2026-11-29/REPRODUCE.md) using one runner command:

```powershell
python -B scripts/run_alu_uvm.py --expected-env-sha 7dd69692af6f408e07908e44717c916fc1236717 --output D:\fresh-alu-output
```

Run this from the pinned clean detached **AMBA** checkout with the qualified
installations and a fresh USB output directory. Raw logs, input/mutation hashes,
failed development attempts and measured waveform figures accompany the report.
Both new milestone PRs remain open for review; no merge is claimed here.
