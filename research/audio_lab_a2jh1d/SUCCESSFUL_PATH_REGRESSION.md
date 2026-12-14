# Successful-path regression

These are actual UI presses on the corrected image. Historical expected results were not edited. Suites that were not run are not claimed.

| Workflow | Result |
|---|---|
| Initial Generate | HD1. Live `fits(592)` returned 1. One open, one FIL allocation, one free. Preview valid, 7 events, notes at 60, duration 240, destination unchanged |
| Repeated Generate | HD9. Zero opens. The same preview stayed valid |
| Shift+Click | Regen. Zero opens. The same seven steps stayed in the preview |
| Root 67 | Notes became 67. The file was not reopened |
| Gate 80 | Duration became 384 |
| Velocity max 100 | Velocities became 100. Restoring root, gate, and velocity max rebuilt notes 60, duration 240, velocity 127 and 126 |
| Phrase 32 against the 64-step record | "Record mismatch", phase `ERR_CHANGED`, preview retired, one open after a passing preflight |
| Fresh matching acquisition | Reacquire and HD7b returned a valid preview |
| Apply, 64 steps | HD7_apply wrote 7 steps |
| Apply, 32 steps | `apply_32` wrote 7 steps |
| Apply, 16 steps | `apply_16` wrote 7 steps |
| Occupied-step confirmation | HD4_enter reached `ST_CONFIRM` with confirmation 1. The later refusal cleared it without writing the preview |
| Failed-acquisition retirement | HD3, HD10, HD11, HD12, and the phrase mismatch cleared the preview |
| Destination staleness | A note edit after the preview, then Apply, left the destination empty. The preview was cleared by the existing busy-apply path. The generated steps were not written |
| Fail-4 | Diagnostic poke 4. End state: destination still empty, preview still valid, recovery 0. The intermediate write was not sampled |
| Fail-7 | Diagnostic poke 7. Recovery became 1, the preview was cleared, and 7 steps remained. A later Apply did not add writes |
| Exit and reentry | Back left Genesis. Entering Audio Lab again and Generating opened the file once and rebuilt a valid preview. The 7 steps from the earlier Apply were still present |

File > Open Project was not repeated. The encoder-in-`ST_ERR` behavior was not changed. Back from `ST_ERR` still returns to configuration.
