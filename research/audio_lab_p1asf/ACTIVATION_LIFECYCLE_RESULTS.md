# P1AS-F activation lifecycle

Image hash `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100` (in memory; no `.ppf` written).

P1AS-R activation **14/14** is preserved (same image, `research/audio_lab_p1asr/results/activation/`). This phase repeated the workflow inside the comparative harness and added the cases below.

| Case | Result |
|---|---|
| Idle Genesis | No render, no alloc, diagnostic line absent |
| Ordinary encoder redraw | REFRESH + render, no alloc, no diagnostic line |
| Capture + presentation | Line `n17 f57048 L54108Y`, status 0, no alloc |
| Already dirty, then Shift+Top | Two renders, line shown, no alloc |
| Repeated Shift+Top | Two lines, `diag_valid` stays 1, no alloc |
| Rapid Back after Shift+Top | Line was painted; FLUSH on leave matches undiagnosed Back; type-7 begin 0 |
| Invalid free-list head (`0x1`) | status 1, line `heap bad`, no alloc |
| Chunks shrunk to ≤48 bytes | `n17 f472 L48N`, fits 0, no alloc (`results/lifecycle_extra.json`) |
| Back / normal UI | `wmode` leaves Genesis. Allocations match an undiagnosed leave |
| Transport-active presentation | **NOT_TESTED** (sequencer-running paint not required to identify the dispatch path) |

No stale diagnostic line is required after leave: the line is painted only from `cfw_genesis_render` while that widget is composed. Leave stops calling it.

The numeric presentation mechanism was not redesigned. Evidence did not show it allocating.
