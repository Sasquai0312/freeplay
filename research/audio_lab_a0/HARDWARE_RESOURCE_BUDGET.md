# Hardware resource budget

Values below are tagged VERIFIED (from repo evidence) or UNKNOWN (not measured on device in A0).

## Processor — VERIFIED

| Item | Value | Evidence |
|---|---|---|
| Device | Polyend Play+ | `target.json` |
| Core | Cortex-M7 | `-mcpu=cortex-m7` |
| ISA | Thumb-2, `thumbv7em-none-eabihf` | `target.json` `cpu` |
| FPU | Hard-float ABI | `-mfloat-abi=hard` |
| Build | clang, `-Oz`, freestanding | `cfw/tools/build.py` `CFLAGS` |

Floating-point instructions are available. Existing CFW already uses `float` for sample rate, LFO Hz, tempo, and envelope math (`mod.c`, `tap.c`, `sliceview.c`). Fixed-point is preferred for hot DSP loops where size/determinism matter, but float is not forbidden by the ABI.

## Firmware image capacity — VERIFIED (0.2h tip)

| Region | Used | Capacity | Free |
|---|---:|---:|---:|
| Extension (`0x60190B00`) | 61,276 | 65,536 | 4,260 |
| Protected reserve | — | 2,048 | must remain |
| Feature budget | — | — | **2,212** |
| Cave | 15,910 | 16,384 | 474 |
| Static CFW RAM | 256 | 256 | **0** |

Source: `research/g6d/00_executive_summary.md` (production candidate accounting). Hardware-validated card image remains `0.2g` with free extension 5,132 / budget 3,084 (`research/g6b1/09_remaining_feature_budget.md`). A0 does not change either image.

Implication: a full Audio Lab UI + DSP in one phase will not fit in 2,212 bytes. A1 must either (1) stage a minimal analyzer behind an existing lab, (2) recover extension bytes first, or (3) keep heavy DSP host-side only until budget exists. **Do not spend the 2,048 reserve.**

## RAM / stack / heap — PARTIAL

| Item | Status |
|---|---|
| Scratch `cfw_ram` | VERIFIED full (256 B) |
| Genesis UI object | VERIFIED 3,208 B heap (`research/g6d`) |
| Snapshot on Apply stack | VERIFIED ~528 B mentioned in G6B.1 budget notes |
| Sample PCM | VERIFIED resides in stock pool RAM; size = frames × channels × 2 |
| Safe analysis scratch | UNKNOWN on device; host proof uses ~1.5 MiB static windows — **not** acceptable on MCU as-is |

A1 must process **chunks** (for example 46 ms YIN windows and 10 ms energy hops) with a few KiB of scratch, streaming across the sample, not buffering the whole file in CFW RAM.

## Audio deadlines — VERIFIED structure, UNKNOWN headroom

| Item | Value | Evidence |
|---|---|---|
| Output block | 256 frames = 2 × 128 interleaved stereo int16 | `AUDIO_OUT_FRAMES` |
| Edit lock | nested `fw_edit_lock_depth`; IRQ off while held | `slice.c` |
| Reader gain hook | every 128 frames | `mod.c` header comment |

Offline analysis must **not** run inside the audio IRQ and must not hold `cfw_edit_lock` for long. Preferred condition: transport stopped (`SEQ_VT_PLAYING` false — symbol present; on-device stop gate not implemented in A0).

## Watchdog / UI — UNKNOWN / PARTIAL

A full-repo search finds **no** `watchdog` / `WDOG` symbol or documentation for Play+ 1.3.0. Related only: `cfw_ram.alive_ms` detects `fw_millis` going backwards after reboot (`slice.h`). UI labs already keep work bounded per encoder/button event and show toasts. Analyze must be cancellable and time-sliced (cooperative chunks on the main/UI path; `docs/DEVELOPING.md` prefers `cfw_app_update` for non-audio work). Exact slice duration is UNKNOWN until instrumented on hardware.

Owner chord checklists Apply **while transport can be running**; Genesis does not document a hard stop-required rule. A1 may still prefer stopped transport for long offline analysis to protect UI and audio headroom — that is a design choice, not a verified firmware prohibition.

## Background workers — UNKNOWN

No FreePlay worker thread API is documented. Assume analysis runs cooperatively on the UI/main path with explicit yields, or is deferred to A1 investigation of stock tasking.

## Emulator caveat — VERIFIED policy

Unicorn emulator timings are **not** physical-device performance. Host DSP timings on x86_64 are evidence of algorithmic correctness only (`host/README.md`).

## Budget recommendation for A1

| Piece | Rough expectation | Fit in 2,212 B? |
|---|---|---|
| Read-only pool adapter + region map | small | likely |
| Chunked energy onset + YIN | medium–large | unlikely alone with UI |
| Full Audio Lab UI (seven-param style) | large | no, without recovery |
| Host/offline tool only | n/a | yes (no firmware cost) |

Primary resource finding: **PCM access is not the blocker; extension size and on-device scratch are.**
