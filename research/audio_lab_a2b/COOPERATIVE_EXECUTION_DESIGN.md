# Cooperative execution design (proposal)

## Safe context

| Context | Allowed? |
|---|---|
| Audio IRQ / `cfw_reader_gain` | **No** |
| Holding `cfw_edit_lock` for DSP | **No** (lock is for short param writes) |
| `cfw_app_update` / UI tick | **Yes** (preferred) |
| Background worker API | **UNKNOWN** — none documented in FreePlay |

## Bounded processing

A1 `al_analyze` is currently a **blocking pull loop** over the source until EOS/cancel. For native UI responsiveness it needs either:

1. External chunking: caller reads N frames, runs a future `al_analyze_pump` (API change — later phase), or
2. Cooperative yield hooks inside analyze (would modify frozen engine — **not done in A2B**).

A2B documents the gap: **current API does not expose incremental resume**. Architectural change required before A2C offline device-like execution claims.

## Transport

Prefer stopped transport for long jobs. Stopping does **not** guarantee exclusive pool access or halt all audio services.

## Cancellation / errors

Source `cancelled` → `AL_ERR_CANCELLED`. Generation mismatch → abort. Failures leave patterns untouched (no Apply in this design phase).

## Progress

Future UI: toast / bar updated between chunks. Watchdog UNKNOWN — keep slices short until measured.

## SD

Prefer Route A. If Route C: never from IRQ; avoid USB-storage windows (`CFW_USB` not on Play+ today).
