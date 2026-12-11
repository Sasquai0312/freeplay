# Linked capacity recheck (A2E-R)

Gate E2 result: **FAIL** for a production-shaped integration under the fixed constraints: 2048 B
reserve, no removal of Genesis functionality, no general linker or loader work. With correct
compiler helpers and no UI at all, the production-shaped core overshoots the feature budget by
**20 B**.

All figures come from the production linker `cfw/tools/link.py` with GC on, against the G6D
worktree `5fbdddf`, using `research/audio_lab_a2d/tools/dry_link_measure.py`. Extension capacity is
65536 B and the feature budget is free − 2048.

## Reproduction of A2D

`make -C research/audio_lab_a2d dry-link-all` regenerated L0–L4 byte-identically. The committed
reports and maps are unchanged in `git status`. Log: `results/repro_dry_link_all.txt`.

| Config | Extension | Δ vs L0 | Feature budget |
|---|---:|---:|---:|
| L0 (G6D) | 61276 | — | 2212 |
| L1 | 62448 | +1172 | 1040 |
| L2 | 62928 | +1652 | 560 |
| L3 | 63400 | +2124 | 88 |
| L4 | 63388 | +2112 | 100 |

## L3 vs L4 explained (`results/l3_l4_section_diff.txt`)

L4's retain root keeps a different set of functions. Comparing the retained input sections in the
two link maps:

| Section | L3 | L4 | Δ |
|---|---:|---:|---:|
| `a2d_session_cancel` | 30 | 0 | −30 |
| `alr_cancel` | 8 | 0 | −8 |
| `a2d_session_bytes` | 4 | 0 | −4 |
| probe text (`a2d_rhythm_probe`, L4 drops error checks and the reuse pass) | 200 | 168 | −32 |
| `a2d_diag_pack` (L4 only) | 0 | 60 | +60 |
| probe silence rodata | 256 | 256 | 0 |
| **Retained total** | 79212 | 79198 | **−14** |

Section alignment turns −14 into the −12 B extension difference.

Implication: **L4's 100 B headroom was optimistic**. It omits cancel, which any real integration
needs, and A2D's helpers were ABI-broken (below).

## New measurements (A2E)

| Config | What is linked | Extension | Δ vs L0 | Free | Feature budget |
|---|---|---:|---:|---:|---:|
| L4c | L4 with corrected helpers (`src/a2e_aeabi.c`) | 63404 | +2128 | 2132 | **84** |
| L5 | Production-shaped core with A2D helpers (ABI-broken; size reference only) | 63492 | +2216 | 2044 | **−4** |
| **L5c** | **Production-shaped core with corrected helpers** | **63508** | **+2232** | **2028** | **−20** |

The production-shaped core (`src/a2e_prod_min.c`) keeps every entry point a real integration
would call:

- `a2e_lab_get(slot)`: the single allocation.
- `a2e_lab_bind`: the Route A pool adapter.
- `a2e_lab_step`: cooperative chunking.
- `a2e_lab_invalidate` and `a2e_lab_cancel`.

It carries no test checksum or layout query, no probe, and no silence buffer.

L5c retained sections (`results/L5c_function_sizes.txt`), 2228 B in total:

| Component | Bytes |
|---|---:|
| Frozen engine (`alr_config_defaults` 84, `alr_init` 168, `alr_cancel` 8, `alr_process` 612) | 872 |
| Corrected helpers (`a2e_udivmod64` 144, `__aeabi_uldivmod` 20, `__aeabi_ul2f` 52) | 216 |
| `memset` | 14 |
| Reader (`init` 98, `read` 164, `cancel` 8, `set_generation` 6) | 276 |
| Session (`init` 58, `begin` 100, `step` 100, `cancel` 30, `finish` 28) | 316 |
| Wrapper (`get` 64, `bind` 276, `step` 144, `invalidate` 20, `cancel` 30) | 534 |

Not yet included:

- The `struct pg` slot accessor: **+24 B**, the linked size of `cfw_pages_genesis`.
- Any user interface: see `PRODUCTION_UI_CAPACITY_ASSESSMENT.md`.

A minimal end-to-end integration therefore needs at least `2232 + 24 + UI` bytes against 2212
available. That is **at least 44 B over without any UI**.

Cave: 15910 / 16384 in every configuration. A2E adds nothing to the cave.

## Not done (scope)

- No reserve reduction, no removal of existing features, no reopening of loader, linker
  provisioning or exhausted-region research.
- No size-optimisation pass of the wrapper or session. The code was measured as written. Any
  optimisation that changes no behaviour would be a separate, owner-approved phase.
