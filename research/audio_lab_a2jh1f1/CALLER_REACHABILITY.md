# Caller reachability

The trace is `research/audio_lab_a2jh1f1/tools/a2jh1f1_caller.py` on the unchanged container, using the disposable card `/tmp/a2jh1f-vplay`. Hooks observe and return. They do not replace `0x60102b10`, `0x600cd09c`, `0x600e6b24`, or `0x601059c4`. The program counter was not redirected.

```bash
python3 research/audio_lab_a2jh1f1/tools/a2jh1f1_caller.py \
  /tmp/a2jh1f1-out/PlayPlus_FreePlay_01.ppf
```

Trace SHA-256 `ae4a360ce57b4fa1ee5658d625e353176bc055a6fbe52288e3488faf966cdcac`.

## Eligible preview

Generate left Genesis in `wmode 7`, preview state 1, valid 1, 7 events, destination hash `882377695`, phase `DONE`, lit 1, confirm 0, recovery 0. A Menu press in that state added no hits on the save handler, `0x60102b10`, or `0x600cd09c`.

## Save after leave

Back left Genesis first: `wmode 0`, valid 0, event count 0, hash 0, phase `CANCELLED`, lit 0, confirm 0, recovery 0, audio session `0x20046648`. Tempo was then set to 90 so the dirty byte was 1. File > Save Project was item 2 of the File menu.

The boot project has no settings file of its own. The first saves, with that file absent, entered `0x600e6b24` and took `0x600e6b4e` (`0x600ccb54` returned 1). They did not enter `0x60102b10`.

The firmware builds `//Project/settings` from parent `/`, name `Project`, and `settings`. A disposable copy of `/Projects/Gamma/SETTINGS` (549 bytes) was written to `/Project/settings` on the emulator card so that predicate could pass. That is card setup. It is not a register edit and not a forced call.

With that file present, File > Save Project did the following:

| Hook | Link register | r0 | Genesis state |
|---|---|---|---|
| `0x600e6b24` Save Project | `0x60105434` | `0x2005fee0` | valid 0, hash 0, phase `CANCELLED`, `wmode 0` |
| Path text at `0x600ccb74` | — | — | `//Project/settings` |
| `0x600ccb54` result at `0x600e6b3a` | — | `0` | file present |
| Dirty branch `0x600e6b7c` | — | `0` | dirty byte was 1 at handler entry |
| `0x60102b10` | `0x600e6b84` | `0x2003c0f0` | still retired |
| `0x600cd09c` | `0x60102b36` | `0x2001cc08` | still retired; screen text already included `Saving project` |

`r1` at the init instruction was 0. The callee sets `r1` to 1 itself. Project name at the call was `Project`. Audio session remained `0x20046648`. Confirm and recovery stayed 0.

The call returned to the pattern screen (`Play Mode`, `Pattern 1`). The project name was still `Project`. Valid, event count, and destination hash were still 0. Phase stayed `CANCELLED`.

## Not reached

`0x601059c4` did not run. Its call at `0x60105a68` is the same function under the same file-present and dirty tests, from the save question. This workflow never raised that question, so that caller stays unexecuted. It was not invoked by jumping to it.
