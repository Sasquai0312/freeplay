# A2J-H4 functional regression results

Bounded checks only (not full seven-lab musical suite).

| Check | Pre | Post |
|---|---|---|
| CFG encoder consumed (no `fw_in_encoder`) | PASS (H4-01) | POST-01 |
| Preview encoder consumed | PASS (H4-02) | — |
| Valid Generate → DONE | PASS | POST-GEN |
| Error fixtures → ERR/CANCELLED | H4-03..07 PASS | — |
| Heap-preflight refusal | H4-08 PASS (st stayed CFG; phase CANCELLED; malloc skipped) | — |
| Back / leave | H4-14 PASS | — |
| Native encoder after exit | H4-18 PASS | POST-18 |
| Startup / rollover symbols | Unchanged (`cfw_reset_init`, `CFW_STARTUP_OWNERSHIP`) | Preserved in build |
| Production verify | H2A 43/43 | H4 43/43 |

Outstanding musical obligations (seven-lab, scale/seed, GAR length suite, Fail-4, Open/Save, mod harness) remain **not** claimed resolved.
