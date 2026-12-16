# Where additional offline work would change the decision

**No additional offline investigation is necessary before deciding whether to authorize planning** [I13, I19, I25, I38]. No material contradiction was identified. The reviewed implementation and failure controls already distinguish specific defects, corrected branches and missing physical evidence. This assessment authorizes no investigation.

| Classification | Register IDs |
|---|---|
| Necessary with a concrete path | None |
| Potentially useful but unjustified now | A02, A03, A04, A05, A06, S01, S07, S08, R03, R06, P01, P03, G01, G02, G03, G04 |
| Unlikely to resolve anything further within the tested boundary | A07, A08, S09, R01, R04, P05 |
| Blocked by unavailable physical behavior | A01, S02, S03, S04, S05, S06, R02, R05, P02, P04, M01, M02, M03, M04 |

The categories are about the remaining question in each row. For example the stock new failure is already known. Whether a real callback can consume the last eligible chunk is a different question. Owner or design decisions cannot be substituted by a longer emulator run.

## Bounded triggers for reconsideration

| New evidence or contradiction | Limited analysis it could justify | Stop when |
|---|---|---|
| An actual GPT holder, USB callback identity or nested allocator trace [U13] | Resolve that concrete registration and its path to malloc/free within its active configuration. | The edge is established, excluded for that configuration, or the next indirect target is unknown. |
| Identified event producer, active descriptor or verified host status semantics [S18, U19] | Correlate that event with the particular wait and destination lifetime. | Software ordering is resolved or remaining timing requires physical observation. |
| A named restart entry that reconstructs the heap [H29] | Determine whether that route crosses the wrapper or clears roots before first use. | A route is bounded or a material bypass is identified. |
| Reproducible project mismatch or writer trace [N21, N22, U20] | Compare that transition with retirement, file ownership and destination binding. | The conflicting action is identified or a missing real-world input prevents attribution. |

These are decision triggers, not proposed work orders. More speculative graph expansion cannot identify the actual callback set. Removing the disk hook would not model a controller. Synthetic seeds cannot prove rear-reset behavior. More event readback cannot measure wire timing. The historical save-question caller is identified but unexecuted. No evidence currently contradicts the observed leave-before-init order [S22].
