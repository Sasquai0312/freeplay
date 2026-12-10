# R5 — Minimal rhythm extraction engine

## Scope

Isolated host-side experimental engine `al_rhythm_min` — **not** a modification of frozen A1.

## Design

- Sequential PCM (int16 interleaved), hop energy (~10 ms)
- Fixed-point-ish abs accumulator → float RMS per hop
- Adaptive threshold from energy EMA + sensitivity
- Min onset separation; peak/velocity from relative energy
- Streaming `alr_process` emit; no PCM frame store beyond the fed chunk
- State: **80 bytes** (`alr_state_bytes`)

## Measurements

| Metric | Value | Kind |
|---|---|---|
| Thumb `-Oz` `.text` | **924 B** | Measured object |
| Host state | 80 B | Measured |
| Event struct | 12 B | Measured |
| Linked ELF | BLOCKED | Toolchain |
| Clean rhythm F1 (20 ms) | **1.000** | Host fixture |
| Hard rhythm F1 (20 ms) | 0.571 | Challenging; reported separately |
| Host CPU (2 s @44.1k) | ~0.15 ms | Host only — not device |

Commands: `make -C research/audio_lab_a2c test eval-rhythm thumb-size`

## Acceptance

Clean criterion F1≥0.95 @ 20 ms — **met** on `fixtures/rhythm_clean.*` (development fixtures; A1 holdouts untouched).

## Native feasibility note

Small code does **not** imply native feasibility. Still required: verified placement for state + stack + output events + acquisition + cooperative pump. `cfw_ram` cannot hold it as static growth; heap session object is a **candidate** only.
