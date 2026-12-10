# Acquisition gate reassessment (A2B)

## Independent decision

Remains **`NATIVE_AUDIO_ACQUISITION_SUPPORTED`**. Not upgraded to OFFLINE_VALIDATED.

## Route A

| Topic | Status |
|---|---|
| Descriptor / planar PCM | VERIFIED / SUPPORTED (CFW + export) |
| `>> 15` frame mapping | Documented; **unit-checked** in A2B harness for synthetic positions |
| Identity vs card WAV | Harness exists (`vdev_export`); **not re-run** (PPF/unicorn missing) |
| Lifetime / replace | PARTIAL — generation idea in adapter; device realloc unproven here |
| Bounds / empty / cancel | Host adapter tests pass |

## Route C

| Topic | Status |
|---|---|
| open/read/close | SUPPORTED |
| Seek | UNSUPPORTED |
| Forward RIFF | Host `al_wav_fwd` pass |
| `CFW_USB` | Not available on Play+ target |
| Native streaming analysis | Not present in CFW today |

## Frozen A1 via genuine firmware PCM

**Not demonstrated** in A2B. Host mock planar → A1 → map **was** demonstrated.

Compilation/memory results **do not** substitute for acquisition validation.
