# Native execution risk register

| ID | Risk | Status | Mitigation direction |
|---|---|---|---|
| X1 | DSP on audio callback | Forbidden | Only `cfw_app_update` / UI cooperative slices (`docs/DEVELOPING.md`) |
| X2 | Watchdog unknown | Unknown | Time-slice + cancel; measure on HW later |
| X3 | Transport running during analyze | Partial | Prefer stopped; do not assume stop ⇒ exclusive pool |
| X4 | Sample replace mid-analyze | Partial | Generation/pointer re-check; abort |
| X5 | SD contention (Route C) | Partial | Prefer Route A; refuse USB storage mode if detectable |
| X6 | UI freeze on long sample | High likelihood | Cooperative hops; progress toast |
| X7 | Size budget overrun | Verified concern | 5.7 KB text vs 2.2 KB free |
| X8 | 41 KiB scratch nowhere mapped | Unknown | Find region or shrink with measured profile |
| X9 | Soft-float helpers if ABI wrong | Controlled | Keep hard-float Play+ ABI |
| X10 | Emulator≠device timing | Inherited | No device claims from host/vdev alone |

## Proposed cooperative model (later validation)

1. User selects sample; transport preferably stopped.
2. Resolve `cfw_sample_get` once; store generation/pointers.
3. Each UI tick: read ≤N frames; run ≤1 pitch window; pump UI; check cancel + pointer stability.
4. On complete: build preview events only — **no Apply in A2A/A2B without owner gate**.
5. Failures leave pattern and sample unchanged.
