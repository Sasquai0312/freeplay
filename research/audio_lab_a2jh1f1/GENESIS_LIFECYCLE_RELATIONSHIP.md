# Genesis lifecycle relationship

The executed call at `0x60102b32` reinitialized the current project while the Genesis-owned preview was already ineligible.

At the init instruction:

| Field | Value |
|---|---|
| Caller | `0x60102b10`, link register `0x600e6b84` (File > Save Project) |
| Project pointer | `0x2001cc08` |
| Project name | `Project` |
| `wmode` | 0 |
| Preview state | 0 |
| Valid | 0 |
| Live event count | 0 |
| Destination hash | 0 |
| Pending confirmation | 0 |
| Recovery lock | 0 |
| Lit | 0 |
| Snapshot phase | `CANCELLED` |
| Audio session | `0x20046648` |

Those are the post-leave values from the existing leave path. The init call did not run against a valid preview, a live event list, or a nonzero destination hash. After it returned, those fields were still clear and the session pointer was still `0x20046648`.

Leave therefore preceded this call in the demonstrated trace. The Menu gesture that reaches Save Project does not enter the handler while Genesis still owns the screen. That is an executed order, not an inference from the address of the handler.

No stale snapshot or stale preview was visible at `0x600cd09c`. No lifecycle defect is established for this caller. The existing leave and invalidation implementation stays as it is. A global project hook is not indicated: the call that was missing from A2J-H1F is the save of an existing dirty project, and the preview was already retired before that save reached init.

The save-question site `0x60105a68` calls this same function under the same file and dirty tests. It was not executed, so it is not a second demonstration and it is not a demonstrated exception. It remains a named UI callback, not an unknown background path.
