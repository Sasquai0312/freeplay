# ACCEPTANCE_GATE_MATRIX — A2J-H1G2

| Gate | Requirement | Result | Evidence class |
|---|---|---|---|
| HG2-01 | Baseline provenance established | **PASS** | Git pins + frozen PPF hash `3840fb65…` reproduced |
| HG2-02 | Existing startup mechanisms reviewed | **PASS** | Static disasm + FreePlay build/verify architecture |
| HG2-03 | Native initialization ordering characterized | **PASS** | Static + **actual synthetic trace** |
| HG2-04 | Candidate boundary identified or rejected | **PASS** | B identified; A/C rejected |
| HG2-05 | CFW memory ownership preserved | **PASS** | No new stock writable; window-only init |
| HG2-06 | Earliest extension access assessed | **PASS** | `cfw_ram_check` / input / audio hooks |
| HG2-07 | Interrupt-side ordering assessed | **PASS** | `mod_live` after zero |
| HG2-08 | Native continuation requirements assessed | **PASS** | LR/`cpsie`/`main` contract |
| HG2-09 | Reset mechanism coverage documented | **PASS** | Synthetic yes; physical warm **unsupported** as validation |
| HG2-10 | Resource feasibility assessed | **PASS** | Estimates only; no link |
| HG2-11 | Verifier compatibility assessed | **PASS** | Existing `kind: bl` |
| HG2-12 | Implementation unchanged | **PASS** | No patch/config/code change; image hash unchanged |
| HG2-13 | Independent blockers preserved | **PASS** | Allocator residual not waived; P2 BLOCKED; S1/B/C unauthorized |

Stopping condition satisfied: **A** — specific startup initialization boundary has sufficient evidence to justify a **separately authorized** offline correction (not performed here).
