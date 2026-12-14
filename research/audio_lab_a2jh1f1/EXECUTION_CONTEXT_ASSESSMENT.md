# Execution context

Classification of the path through `0x60102b32`: **B. A project save that was reached only after Genesis had already retired the snapshot and the preview.**

| Context | Result | Basis |
|---|---|---|
| Before Genesis initialization | Not a startup function | The only callers are the Save Project menu slot and the save-question callback. Neither has a direct `bl`. Hooks were installed after boot, so this row is the caller scan, not a boot trace |
| During normal stock startup | Same | No reference from a reset vector or a boot `bl` |
| After Genesis has exited | Executed | File > Save Project after Back. Init link register `0x60102b36` |
| While Genesis is active | Not entered | Menu while `wmode` was 7 and the preview was valid produced no hits |
| During project replacement | Not this loader | Open Project is the other `bl` to `0x600cd09c`, at `0x600d3186`. This execution kept the name `Project` |
| During reset or recovery | Not indicated | The callers are UI slots. Recovery lock was 0 and was not part of this path |

Demonstrated order for the executed call:

1. Preview was valid (hash `882377695`, phase `DONE`).
2. Menu did not enter `0x600e6b24` or `0x600cd09c`.
3. Leave set valid 0, event count 0, hash 0, phase `CANCELLED`, lit 0, and left the session pointer allocated.
4. File > Save Project then entered `0x60102b10` and `0x600cd09c` with those retired values still in place.

The absent-file saves demonstrate the gate rather than a second context: `0x600e6b24` runs from the menu, and `0x60102b32` runs only after `0x600ccb54` returns 0 and `project + 0x1ec` is nonzero.

The save-question caller is identified and was not executed. Its reachability while a preview is eligible is not a demonstrated order. Both callers are UI dispatch with the same gate. Nothing in the image installs `0x60102b10` as a deferred callback.
