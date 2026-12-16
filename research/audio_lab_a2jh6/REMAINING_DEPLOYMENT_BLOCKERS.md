# Open deployment dependencies

**P2 remains BLOCKED.** The three retained residuals are independent. No hardware evidence was generated in H6. None of the mitigations below waives a residual.

- **STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED** — A01–A06. Empty lock tails, uncertain GPT1 and USB allocator reachability, concurrent walk, check/use interval, allocator mutation and the post-boot nonreturning null path [V10, S12, U13].
- **STOCK_STORAGE_COMPLETION_RESIDUAL_DEFERRED_NOT_WAIVED** — S01–S08 and the storage side of R05. Event producer, success and failure quiescence, direct/bounce selection, cache and region suitability, removal, mount concurrency and file-content stability [S15, C17, U18–U20].
- **RESET_HANDLER_BYPASS_RESIDUAL_DEFERRED_NOT_WAIVED** — R02, R03 and R05. Authentic AIRCR and rear reset, alternate entry, prior heap references and reset during acquisition. R06 separately requires a policy for uncertain edits across reset [Y23, U25, Y26, H29].

Further dependencies include live destination protection and restore outcomes, persistent project integrity, MIDI output and note release, transport timing, native sample and synth behavior, authentic audio interrupts, candidate identity, recovery and protection of owner data [C07, C03, O32, U37, I38].

## Disposition accounting

Each record has a single primary disposition. Every unresolved row constrains broad deployment, including rows whose next evidence type is physical. The “closed” designation is restricted to the named software contract.

- **Retain as a deployment blocker** (18) — A01, A02, A03, A04, A05, A06, S01, S02, S03, S06, S07, S08, R03, R05, P03, G01, G02, G03.
- **Consider closed based on existing verified evidence** (7) — A07, A08, S09, R01, R04, P01, P05.
- **Require physical observation** (9) — S04, S05, R02, P02, P04, M01, M02, M03, M04.
- **Require an explicit owner risk decision after evidence review** (1) — R06.
- **Require separately authorized diagnostic planning** (1) — G04.
- **Require separately authorized targeted offline research** (0). No new concrete contradiction or lead requires this before a planning decision.

Only seven bounded mitigations are closed. The other 29 records remain open. Physical observation by itself cannot endorse a policy or certify universal absence of races.
