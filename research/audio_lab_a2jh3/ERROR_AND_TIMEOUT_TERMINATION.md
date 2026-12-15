# A2J-H3 error and timeout termination

## Returning failure paths exercised (emulator)

| Scenario | Induction | Observed | Publish |
|---|---|---|---|
| H3-03 trailing bytes | Matched 81 B GAR snap | `CANCELLED` / ERR | No |
| H3-04 truncated | Matched 40 B GAR snap | `CANCELLED` / ERR | No |
| H3-05 missing file | Matched empty AudioLab snap | `CANCELLED` / ERR | No |
| H3-06 native read fail | `fail_next_read` → inject `disk_read` result 4 | `CANCELLED` / valid=0 | No |
| H3-07 close fail | `f_close` second call forced result 9 | `CANCELLED`; `close_arm.fired=1` | No |
| H3-13 after failure | Miss snap then valid snap | Fail then `DONE` | Second only |

## Static stock paths (F0A; not re-executed physically)

| Failure | Behavior (static) |
|---|---|
| Transfer-start failure | Non-success return; no wait success path |
| Completion-event timeout (`0x37de`) | Wait returns failure → outer failure 1 | 
| Data / controller status error | Non-`0x734` status → `0x709` |
| Short `fw_file_read` | Application closes FIL and returns 0 |
| Missing open | Open returns 0; FIL freed on measured F0A paths |
| Close FatFs result 9 | Wrapper returns 0 after sized-delete of FIL (F0A) |

## Destination safety after returning failure

| Object | After returning fail? |
|---|---|
| Stack `rec` / `extra` | Frame still live until `a2jh1_read_rhythm` returns; no publish |
| FIL | Returning close paths free FIL (F0A + H3 close-arm / error closes) |
| FS / card bounce | Native objects; not released by Audio Lab |

## Critical distinction

A failed **asynchronous** transfer that continued after destination release would be a lifetime hazard. Static stock success/failure paths examined here are **synchronous waits** inside `disk_read` before return to FatFs. Emulator inject returns immediately without modeling in-flight DMA.

**H3-12 BLOCKED:** transfer-timeout path not reachable while the emulator hooks `disk_read`.

Unresolved: physical abort / quiescence on media removal mid-transfer (see `CARD_REMOVAL_AND_CONCURRENCY_RESIDUALS.md`).
