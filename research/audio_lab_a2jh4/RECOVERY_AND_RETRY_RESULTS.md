# A2J-H4 recovery and retry results

| Scenario | Result | Notes |
|---|---|---|
| Retry Click in ERR (missing GAR) | Stays ERR | H4-11 |
| Shift+Click in ERR | Stays ERR | H4-12 |
| Bottom in ERR | `applied==0`, stays ERR | H4-13 — no stale Apply |
| Back from ERR | → CFG, `prev_valid==0`, then leave | H4-14 |
| Recovery flag + Click | “Recovery required”, stays ERR | H4-15 |
| Recovery + encoder (pre) | `fw_in_encoder` fired | H4-16 — defect |
| Recovery + encoder (post) | Consumed; see postcheck | POST-09/10 |
| Fail then valid snap Generate | DONE | H4-17 |
| After leave, native encoder | `fw_in_encoder` fires | H4-18 / POST-18 |

Recovery was not cleared to force a pass. Preview Apply remains gated on `ST_PREV`.
