# A2J-H3 card-removal and concurrency residuals

Bounded assessment only. No physical media removal. No full filesystem concurrency implementation study.

## Relevant stock behaviors (prior + static)

| Topic | Status |
|---|---|
| Card-presence / drive checks in `disk_read` | Drive ≠ 2 → result 4 (static) |
| Returning failure on missing open | H3-05 PASS (`CANCELLED`) |
| Injected `disk_read` failure mid-acquisition | H3-06 PASS (`CANCELLED`, no publish) |
| Transfer-abort on removal during wait | **Not established** offline |
| Native lock coverage (card `+0x2b8`, host `+0x88`) | Static take/release around transfer; removal races not proven |
| Live file handle ⇒ stable content | **Not guaranteed**; concurrent writers / remount unresolved (F0A blocker) |

## Potential hazards retained

1. Card removal during an in-flight physical transfer could interact with wait/timeout/abort paths that the emulator never executes.
2. Another writer changing `/AudioLab/source.gar` between the 80-byte read and the 1-byte EOF probe could theoretically alter trailing-check semantics; native locking for that race was not proven.
3. Filesystem cache inconsistency if SD image is mutated after a snap that baked FS caches into RAM (H1G3A lesson) — H3 avoided this with matched snaps.

## Preservation

Unresolved SD removal, filesystem concurrency, and file-content consistency remain **independent deployment blockers** (see `REMAINING_DEPLOYMENT_BLOCKERS.md`). They are not waived by H3 emulator PASS results.
