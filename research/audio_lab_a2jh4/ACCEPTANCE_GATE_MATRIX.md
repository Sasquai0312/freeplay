# A2J-H4 acceptance gate matrix

| Gate | Requirement | Result | Evidence class |
|---|---|---|---|
| H4-A01 | Exact baseline established | **PASS** | H3 head `f8d4813…`; H2A PPF then H4 PPF |
| H4-A02 | Matched fixture provenance | **PASS** | `ERROR_STATE_FIXTURE_PROVENANCE.md` |
| H4-A03 | Historical residual reconciled | **PASS** | H1A/H1D/H1F + static path |
| H4-A04 | Input ownership contract characterized | **PASS** | `INPUT_DISPATCH_OWNERSHIP.md`, `STATE_INPUT_CONTRACT.md` |
| H4-A05 | Error-state behavior reproduced | **PASS** | H4-03..08 |
| H4-A06 | Native forwarding assessed | **PASS** | H4-09/10 `fw_in_encoder` hooks |
| H4-A07 | Native state changes assessed | **PASS** | Tempo unchanged; menu captions changed; Genesis fields stable |
| H4-A08 | Concrete defect established or not | **PASS** | Defect **established** |
| H4-A09 | Minimal correction only if justified | **PASS** | ST_ERR encoder consume |
| H4-A10 | Stale preview remains invalid for Apply | **PASS** | H4-13 `applied==0` |
| H4-A11 | Recovery restrictions preserved | **PASS** | H4-15 recovery click toast |
| H4-A12 | Valid acquisition and retry preserved | **PASS** | H4-17; POST-GEN; H4-11 retry |
| H4-A13 | Ordinary Genesis exit preserved | **PASS** | H4-14 |
| H4-A14 | Native controls restored after exit | **PASS** | H4-18 / POST-18 |
| H4-A15 | Startup and rollover corrections preserved | **PASS** | Build retains `cfw_reset_init` / ownership |
| H4-A16 | Verifier and resources preserved | **PASS** | 43/43; cave/span delta 0 |
| H4-A17 | Independent blockers preserved | **PASS** | `REMAINING_DEPLOYMENT_BLOCKERS.md` |
