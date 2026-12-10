# Cooperative processing findings

## Interface

`init → begin → (read + process_step)* → finish/cancel` via `a2d_session_*` + `a2d_reader_*` + `alr_process`.

## Bounds (design / host)

| Parameter | Guidance |
|---|---|
| Max frames / step | Caller-chosen; host tests use 256 |
| Work / step | One `alr_process` over that chunk (~128 B stack frame) |
| State between steps | Session + reader position |
| Cancel | `alr_cancel` / `a2d_session_cancel` |
| Failure cleanup | Phase → ERROR/CANCELLED → `finish` → READY (no free) |
| Sample lifetime | Generation check in reader (stale → error) |
| Progress | `frames_done`, `events_total` |

## Scheduling candidate

`cfw_app_update` remains a **candidate only**. Not proven safe; watchdog/timing **UNKNOWN**. Do not run from audio IRQ.

## Gate C1

**PARTIAL** — host cooperative API demonstrated; native context unproven.
