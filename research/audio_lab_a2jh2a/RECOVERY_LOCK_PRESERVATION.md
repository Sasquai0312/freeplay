# Recovery-lock preservation (mandatory)

## H2A09

1. Fail-7 via diag poke `7` + Apply → `recovery==1` on production-owned UI.
2. Near-wrap + SysTick wrap.
3. **Same UI address**; `recovery` remains **1**.
4. Apply attempt: native steps unchanged.
5. Leave + reentry: same UI, `LOCK` text, `recovery==1`.

Baseline (pre-correction) reproduced unlock-by-abandonment (`ORIGINAL_DEFECT_REPRODUCTION.md`). Correction closes that defect without changing recovery policy.
