# Resource feasibility

Measured on the reproduced A2J-H1D image:

| Item | Value | Class |
|---|---|---|
| Extension span | 62,856 | measured |
| Permitted span | 63,488 | measured ceiling |
| Feature margin | 632 | measured |
| Protected reserve | 2,048 | unchanged policy |
| Session | 84 | measured, `genesis_audio_get` |
| FIL chunk | 600 for a 592-byte payload | measured formula, transient |
| `check_code` | 0 errors | measured this phase |
| `genesis_heap_fits` | 104 bytes, leaf | measured |
| `genesis_audio_load` stack | `sub sp, #0x104` | measured in A2J-H1D and unchanged |

No correction was linked, so every corrective size below is an estimate.

| Approach | Executable | Runtime memory | Margin |
|---|---|---|---|
| No code change | 0 | 0 | 632 remains |
| PRIMASK only inside the two stock lock tails | a few dozen bytes if the bodies live in the extension; the tails themselves are stock | no added heap object; IRQs deferred for one malloc or free | likely inside 632, unmeasured |
| Same mask extended through `operator new` but not through `f_open` | requires a change inside `fw_file_open`, not only the extension | same | unmeasured stock patch |
| Mask across the whole of `fw_file_open` | not recommended | defers audio for the filesystem open | not estimated, because it is the wrong boundary |
| Session-owned FIL | not available through `fw_file_open` | 600 bytes held for the session if a different reader existed | not a candidate |

The 2,048-byte reserve is not available for this. A later authorized correction still has to link under 63,488 and pass `check_code`.
