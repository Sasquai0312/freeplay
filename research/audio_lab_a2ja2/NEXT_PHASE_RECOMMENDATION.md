# Next phase

Primary decision: `A2JA2_SOURCE_INTEGRITY_PARTIAL`.

Recommendation: perform an offline dependency audit before choosing the next implementation phase.

A2J-B does not start. P2 stays blocked. No decision here authorizes hardware installation.

## Why this decision

The phase characterized the remaining holes and did not close them.

- In-place PCM after a finished analysis is still consumed (SI2). In-place PCM after a preview still Applies (SI3, SI4, SI8). That is a demonstrated defect of the current tuple check.
- A same-slot frame-count change is rejected by the consume path (SI1). A synthetic rate change is rejected by the consume path and is not rejected by Apply (SI6).
- Exit during a session that was read as `GA_RUN` cancels that session (SI10). That is not proof a stock voice has released the PCM.
- Project load that might skip the leave tick was not executed (SI5). SL5 stays blocked.
- No verified native revision, mutation callback, or project generation id exists to adopt. A PCM scan was not implemented, because the channel pointer is not safe to chase for a content hash.

The result is partial. Offline validation would require the PCM and project holes to be closed. The resource gate was never reached, because no correction was compiled. The native-surface audit finished, so this phase is not blocked on missing research notes. A native identity id is absent, and authentic project-load testing is absent. Those two facts sit inside the partial result.

## Why an offline dependency audit is the next step

The two open proofs are not more searching of the same CFW symbols.

1. Pointer lifetime and concurrent readers. A content check is only meaningful if the channel buffer stays mapped for the whole read and no audio path mutates it during that read. That has not been established. Until it is, another identity patch would either miss PCM edits or dereference an unverified pointer.
2. Project-object lifetime. The missing evidence is one authentic load trace: view close, tick, project pointer, pool pointer, and whether the old channel pointers stay mapped. A name compare after chasing those pointers is the unsafe order.

That audit should decide the following implementation phase. It might conclude that snapshot semantics need an owner decision, that a project-load trace has to be built before any invalidation hook, or that a lifetime-safe check needs a separately authorized capacity-recovery phase. This recommendation does not start that recovery, and it does not start A2J-B.
