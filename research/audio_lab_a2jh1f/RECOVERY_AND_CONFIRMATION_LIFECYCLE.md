# Recovery and confirmation

## Confirmation

Occupying steps 0..15 before preview, then Apply, armed the existing replace prompt.

| Step | st | confirm | valid | hash | Where |
|---|---|---|---|---|---|
| Preview on the occupied track | 1 | 0 | 1 | 2594088703 | Genesis |
| Apply | 3 | 1 | 1 | 2594088703 | Toast `Apply=replace Back=cancel` |
| Back | 1 | 0 | 1 | 2594088703 | Still Genesis. Preview kept |
| Back from configuration | 0 | 0 | 0 | 0 | Phase `CANCELLED`, `lit` 0 |

The first Back clears `confirm_replace` and returns to the preview. It does not leave. The project menu is not reachable with confirmation still set, on this gesture. The leave that follows retires the preview. A later enter therefore has nothing pending to Apply.

Occupying a step after the preview is a different case. Apply then sees a destination hash mismatch, invalidates, and does not arm confirmation. That happened in an earlier attempt in this phase. The armed row above is the one where the hash still matched.

The leave tick itself does not clear `confirm_replace`. The executed leave never needed it to, because Back had already cleared confirmation. The next enter calls `invalidate`, which clears it if a visit ended some other way. No such other way was executed.

## Recovery

The lock was armed by the existing harness poke `diag_fail_at = 7` and then Apply. That poke is a controlled invocation. Leave, Open, and the later Apply were button presses.

| Step | Project | recovery | phase | valid | Apply |
|---|---|---|---|---|---|
| After the poked Apply | `Project` | 1 | `DONE` | 0 | Preview dropped, state error |
| After leave | `Project` | 1 | `CANCELLED` | 0 | View is down |
| After Gamma loads | `Gamma01` | 1 | `CANCELLED` | 0 | Load did not clear the lock |
| After reenter | `Gamma01` | 1 | `CANCELLED` | 0 | Enter did not clear the lock |
| Apply | `Gamma01` | 1 | `CANCELLED` | 0 | Stays blocked |

`invalidate` does not clear `recovery`. The project load does not either. Shift+Back while the lock is set toasts `Recovery required` and does not clear it. This phase did not clear the lock. That matches the existing contract: the lock lasts until the object is gone at the next power-on.
