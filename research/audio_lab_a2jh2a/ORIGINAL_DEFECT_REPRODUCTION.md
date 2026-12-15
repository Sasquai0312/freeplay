# Original defect reproduction (unchanged baseline)

Image: frozen H1G3 `23637235…` with matched snap.

| Observation | Result |
|---|---|
| Before wrap | pages→UI→session chain; Fail-7 `recovery==1`; owned chunk total **6560 B** |
| After near-wrap + SysTick | CFW roots cleared; UI `0`; six objects still allocated |
| After reopen | New UI; **`recovery==0`** (unlock-by-abandonment) |

Evidence: `evidence/original_defect_repro.json`.
