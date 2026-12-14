# Snapshot and recovery lifecycle under reset

## Leave tick (not reset)

HG9 and the preserved A2J-H1F results:

- Snapshot phase DONE → CANCELLED via `genesis_audio_retire`.
- Preview valid → 0; live events → 0; destination hash → 0.
- Session object remains allocated.
- Recovery lock is not cleared by leave.
- Confirmation is cleared by Back before leave in the H1F matrix; leave itself is not the confirmation policy.

## Detected warm reset

`cfw_ram_check` zeros `cfw_ram`, including `pages`. Genesis UI and session become unreachable through CFW owners. They are not freed. Preview and snapshot state in those objects are abandoned, not formally retired. A later cold-path allocation creates new objects. No old preview is eligible through the new chain.

## Early-miss warm reset

`cfw_ram_check` does not clear owners. Preview/snapshot/recovery bytes living in the heap UI/session are not retired by the check. If the stale pages pointer is still used, those fields can still be read. If `pages` is later overwritten with a new allocation, the old preview is orphaned rather than retired through the leave path.

## Recovery policy

Recovery is a heap UI latch (`genesis_ui.recovery`). Reset detection does not define recovery policy. This phase does not assume that a reset authorizes clearing recovery. Distinguishing state retirement (preview/snapshot/hash) from recovery policy remains required. HG8 showed recovery=1 before a short-alive synthetic miss; the miss does not itself clear or preserve that byte through a live Lab view after the process boundary.

## Confirmation

HG7 did not reach `confirm_replace=1` (Apply on an empty destination returned to configure without confirmation). Confirmation across reset stays NOT_TESTED.
