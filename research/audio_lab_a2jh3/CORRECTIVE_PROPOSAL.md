# A2J-H3 corrective proposal

## Finding

No application-level **DMA destination lifetime defect** was established for the current GAR1 acquisition path.

Observed order:

1. Stack destinations live for the entire synchronous `a2jh1_read_rhythm` call.
2. FatFs/`disk_read` destinations for file data are the FIL sector window (and FS window for metadata), not the 80 B stack record.
3. Returning close paths free the FIL after reads complete (static + emulator).
4. Publish occurs only after successful close + validation.

Physical completion-event producer and DMA quiescence remain **unproven**, not a newly discovered software bug requiring a patch.

## Alternatives evaluated (not implemented)

| Alternative | Dependency resolved | Remaining | Cost estimate | Notes |
|---|---|---|---|---|
| Retain existing implementation | N/A — no established app defect | Physical ISR/DMA, card removal, FS races | 0 B cave / 0 persistent | **Preferred** |
| Extend destination hold past unverified event | Would not create physical proof offline | Same physical blockers | &gt;0 cave | Unauthorized to link |
| Force bounce / align stack buffers | Misaligned `extra` is logical-only today | Does not prove DMA | small | Unnecessary given observed paths |
| Add permanent sector buffer in CFW | None established vs native FIL window | Budget / ownership | ≥512 B + glue ≫ 454 cave | Rejected without insufficiency proof |

## Authorization

No corrective link is authorized or proposed for merge. Resource budgets (632 B margin, 454 B cave, 2048 B reserve) are preserved without change.
