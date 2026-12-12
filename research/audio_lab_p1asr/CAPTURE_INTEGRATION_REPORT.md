# P1AS-R Capture Integration Report

## Transplant

Validated P1AS numeric capture (`genesis_heap_probe_run`) integrated into the independent G6D diagnostic image via:

- `research/audio_lab_p1asr/src/genesis_heap_probe.{c,h}`
- `tools/p1asr_inject.py` (symbols, TU, UI fields, Shift+Top, optional render)

## Retained contracts

| Contract | Status |
|---|---|
| Shift+Top activation in `ST_CFG` | Retained |
| `genesis_heap_probe_run` | Retained |
| Signed-size / MSB rejection | Retained |
| Bounded traversal (`GHP_WALK_MAX`) | Retained |
| Read-only free-list inspection | Retained |
| Invalid-metadata rejection | Retained |
| Numeric result storage in owned UI fields | Retained (`g->diag` @ 3208) |
| No dynamic allocation in probe | Retained |
| No extension BSS | Retained |
| Double-walk snapshot consistency | Retained |
| Floyd cycle detection | **Narrowed** — cycles fail-closed as `GHP_ERR_LIMIT` via walk max (size trade for 2048 reserve on present image) |

## Destination UI ownership

- Fields appended after G6D `csource/seed_dir` tail only.
- Inject aborts if Audio Lab markers are present.
- Static asserts lock `diag@3208`, `diag_valid@3240`, `sizeof==3244`.

## Size (linked)

| Mode | Ext B | Margin vs 63488 | Reserve (≥2048) |
|---|---|---|---|
| Independent baseline | 60840 | +2648 | PASS |
| Capture-only | 61164 | +2324 | PASS |
| Capture+presentation | 61436 | +2052 | PASS |

## Host model

`tests/test_heap_probe_host.py` — PASS (OK / no-fit / signed size / OOB / empty / self-loop→LIMIT).

## Firmware-backed capture (present image)

From `results/activation/activation.json`:

- status OK, count 17, total 57048, largest 54108, fits_need Y
- line shown: `n17 f57048 L54108Y`
- no extension-LR `_malloc_r` during capture phase
