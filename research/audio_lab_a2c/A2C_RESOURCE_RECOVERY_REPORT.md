# A2C Resource Recovery Report

**Phase:** A2C-R — Resource Recovery and Alternative Architecture Research  
**Primary decision:** `AUDIO_LAB_RESOURCE_RECOVERY_PARTIAL`  
**Development direction:** `CONTINUE_RESOURCE_ARCHITECTURE_RESEARCH`  
**Hardware deployment:** NOT AUTHORIZED (restricted research only)

## Executive summary

A2B blockers remain material: complete A1 cannot place under the G6D tip feature budget (2212 B) and has no verified location for ~41 280 B scratch. A2C recovered a **compact rhythm-only** experimental engine whose Thumb `-Oz` object text (**924 B**) is under the tip feature budget and meets the clean rhythm F1≥0.95 gate on development fixtures. Runtime allocation for even this tiny state is still **unverified** on device (no exclusive region proven). Linked ELF measurement remains **BLOCKED** (no ARM-capable `ld.lld`). No modular executable loader evidence was found. Native reusable DSP analysis primitives were not identified.

## Frozen baselines (resolved)

| Label | Full commit |
|---|---|
| A0 | `e46de7a442afc7cb4e66a64c8a73ca2c29e9328f` |
| A1 | `76eeccabbd41d41d4f08aec8c37acb3d0e93b744` |
| A2A | `3fb8eebbda5086cd9c3d50512826ba16d6d576cb` |
| A2B | `a0fbf7113f4e51def88ff405f9e43fb60d768ad4` |
| G6D | `5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c` |

Branch: `cursor/audio-lab-a2c-resource-recovery` (from A2B tip). A1 algorithms untouched.

## A2B reproduction

`make frozen` and `make test profiles cost thumb-link` in `research/audio_lab_a2b` — **PASS** (exit 0).  
Core `-Oz` object text **5686**; +acq **6546**; scratch **41280**; feature budget **2212**; `LINKED_ELF: BLOCKED`.

## Track outcomes (one line each)

| Track | Outcome |
|---|---|
| R1 Executable capacity | No new verified free executable region; tip budget still 2212 B after 2048 reserve |
| R2 Runtime memory | `fw_operator_new` heap ranges evidenced; no free/delete for general scratch; capacity UNKNOWN |
| R3 Modular execution | **UNSUPPORTED** within investigated scope (no loader/overlay evidence) |
| R4 Native DSP | Visualization/playback helpers only; not reusable analysis primitives |
| R5 Minimal rhythm | Host F1=1.00 clean; Thumb text 924 B; state 80 B |
| R6 Minimal pitch | Bass fixture F1=1.00; text 1718 B; state 2144 B; melody probe weak |
| R7 Cooperative API | Designed + used by min engines; native context still unproven |
| R8 Genesis recovery | Prior G5E work already applied; further cuts need regression; not spent here |
| R9 External fallback | Host A1 path remains viable fallback; native SMF import **not** established |

## Primary decision rationale

Useful recovery evidence exists (compact rhythm object fits tip **object** budget; pitch bass probe is small vs A1), but **executable placement is not fully verified** (linked size unknown) and **runtime memory ownership/lifetime for any candidate remains unresolved**. Hence **PARTIAL**, not VALIDATED or SUPPORTED.
