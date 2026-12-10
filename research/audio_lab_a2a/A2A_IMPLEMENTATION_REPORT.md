# A2A Implementation Report — Native Audio Acquisition & Embedded Compilation

## A. Phase status and primary decision

**Phase A2A complete (research only).**

Primary decision: **`NATIVE_AUDIO_ACQUISITION_SUPPORTED`**

Route A has strong, traceable FreePlay/stock structural evidence that decoded planar int16 pool PCM is the real sample used by Slice preview and Slice→To Folder export. An experimental sequential `al_source` adapter matching that layout was implemented and host-tested. Firmware-backed end-to-end identity proof in this environment is **blocked** (missing `PlayPlus_v1.3.0.ppf` and `unicorn`), so acceptance gates for `OFFLINE_VALIDATED` are **not** met.

Thumb object spike of frozen A1 core succeeded under the verified Play+ ABI (`thumbv7em-none-eabihf`, Cortex-M7, hard-float): **≈5 686 B `.text` at `-Oz`** (objects only; not CFW-linked). That alone exceeds the A0 tip free extension budget (~2 212 B).

## B. Git provenance and baseline preservation

| Item | Value |
|---|---|
| A0 | `cursor/audio-lab-a0-feasibility` @ `e46de7a442afc7cb4e66a64c8a73ca2c29e9328f` — `AUDIO_LAB_FEASIBILITY_PARTIAL` |
| A1 | `cursor/audio-lab-a1-portable-dsp` @ `76eeccabbd41d41d4f08aec8c37acb3d0e93b744` — `AUDIO_DSP_HOST_VALIDATED` |
| A2A branch | `cursor/audio-lab-a2a-native-acquisition` |
| Production CFW | Unmodified (no Audio Lab link/hooks) |
| Merge / flash | Not done |

Inherited constraints preserved (Route C PARTIAL/no seek; no `fw_audio_out`; no microtiming Apply; external MIDI only; channel not stored; watchdog unknown; A1 scratch ≈41 280 B; host text ≠ Thumb; holdout F1≈0.67; vibrato over-seg).

## C. Frozen A1 regression

| Check | Result |
|---|---|
| `make fixtures && make test` (A1) | Pass |
| `make eval` hard acceptance | All true (clean 100%, melody F1 1.0, rhythm F1 1.0, silence OK) |
| Genesis host regression | Pass |
| Toolchain | Ubuntu clang 18.1.3; Linux x86_64 (see `results/a2a_env.txt`) |
| Algorithms | Untouched |

Copy: `results/a1_frozen_eval_report.json`.

## D. Route A discovery

See `NATIVE_SAMPLE_POOL_MAP.md`, `ROUTE_A_ACQUISITION_REPORT.md`, `SAMPLE_DESCRIPTOR_EVIDENCE.md`.

Key evidence: `cfw_pool_sample` (`sliceview.c:75-90`) fills `struct sample` from pool entry vectors; `export.c:write_wav` writes `smp->ch[c][f0+i]` as 16-bit PCM WAV — same buffers Slice draws. `vdev_export.py` already walks live emulator pool with identical offsets when PPF+unicorn are available.

## E. Route C discovery

See `ROUTE_C_ACQUISITION_REPORT.md`. Verified open/read/write/close symbols; **no** `f_lseek` in Play+ `symbols.ld`. Host forward-only WAV reader (`al_wav_fwd`) demonstrates sequential RIFF traversal without seek. Still not a native SD claim.

## F. Sample identity / PCM format

Structurally: planar signed int16 LE, 1–2 channels, float Hz rate, frames at `ENT_FRAMES`. Identity vs card WAV: proven in production export path logic; **not** re-measured on emulator here (`results/vdev_probe_status.txt` BLOCKED). See `PCM_FORMAT_VALIDATION.md`.

## G. Sequential source adapter

`al_sample_source` + pool-entry layout helpers + `al_wav_fwd`. Tests: planar identity, start/end window, cancel, invalidation generation, empty reject, frozen A1 e2e on planar A4, forward WAV. **Class: mock/layout/host — not firmware-backed.** See `NATIVE_SOURCE_ADAPTER.md`.

## H. End-to-end offline acquisition

Host planar → frozen A1 → MIDI 69 for A4: pass (mock). Firmware-backed Selected sample → pool → A1: **not run** (PPF/unicorn missing).

## I. Thumb compilation

ABI matches `target.json`. `-Oz` text sum ≈ **5686** B; `-O2` ≈ **8629** B. Undefs include `fabsf`/`log2f`/`sqrtf`/`powf`/`lrintf`, `memset`/`memmove`, `abs`, plus internal pitch refs when objects separate. See `THUMB_COMPILATION_REPORT.md`.

## J. Preliminary resource budget

Scratch still ≈41 280 B caller-owned; Tip free code budget too small for full core without recovery. Runtime RAM availability for scratch **UNKNOWN** (do not equate image free space with RAM). See `PRELIMINARY_RESOURCE_BUDGET.md`.

## K. Capability matrix

| Capability | Class | Scope |
|---|---|---|
| Route A descriptor discovery | **VERIFIED** | `target.h` + `cfw_pool_sample` |
| Route A raw PCM access | **SUPPORTED** | Structural + export consumers; live e2e blocked here |
| Route A sample lifetime | **PARTIAL** | Empty/null known; import realloc unresolved on device |
| Route C sequential FS | **SUPPORTED** | open/read/close symbols + CFW usage |
| Route C seek | **UNSUPPORTED** / PARTIAL retained | No symbol |
| Source identity verification | **PARTIAL** | Export logic strong; vdev compare blocked |
| PCM format verification | **SUPPORTED** | int16 planar 1–2 ch via CFW |
| Sequential adapter | **SUPPORTED** (host/layout) | Experimental |
| End-to-end offline DSP (firmware-backed) | **BLOCKED** | No PPF/unicorn |
| Thumb compilation | **SUPPORTED** | Objects compile; not linked |
| Linked firmware size feasibility | **BLOCKED** | ~5.7 KB text ≫ ~2.2 KB free tip |
| Runtime memory feasibility | **UNKNOWN** | Scratch size known; region availability not |
| Native execution feasibility | **UNKNOWN** | Risks documented |
| Physical hardware readiness | **BLOCKED** | No flash/device trial |

## L. Acceptance gates

| Gate | Result |
|---|---|
| 1 Traceable native route | **Pass** (Route A structure) |
| 2 Identity/format/bounds/ownership | **Partial** — ownership read-only assumed; lifetime gaps |
| 3 Bounded sequential reads, no mutate | **Pass** (adapter design + tests) |
| 4 Genuine firmware-backed audio correct | **Fail / Blocked** |
| 5 Retrieved audio → frozen A1 reproducible | **Pass host mock only** |
| 6 Host regressions unchanged | **Pass** |
| 7 HW uncertainties documented | **Pass** |

⇒ Not `OFFLINE_VALIDATED`. Decision **`SUPPORTED`**.

## M. Risks / blockers

See `NATIVE_EXECUTION_RISK_REGISTER.md`. Top blockers: missing PPF/unicorn for vdev proof; size budget; scratch RAM region unknown; watchdog unknown.

## N. Deliverables / reproduce

```bash
cd research/audio_lab_a2a
make test          # layout/host adapter tests
make thumb         # isolated Thumb objects
make a1-frozen     # re-check A1 + Genesis
python3 tools/vdev_pool_pcm_probe.py  # exits 2 if PPF/unicorn missing
```

## O. Recommended A2B scope

See `A2B_IMPLEMENTATION_PLAN.md` — vdev PCM identity when firmware available; size recovery / profile cut; still no Apply/UI/flash without approval.

## P. Hardware deployment status

**No hardware deployment. No production CFW link. No flashable Audio Lab image. No native MIDI Apply.**
