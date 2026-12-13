# Next phase

Primary decision: `A2JD0_DEPENDENCY_AUDIT_COMPLETE`.

Immediate next action: owner review of the snapshot architecture.

A2J-B does not start. P2 stays blocked. This choice does not authorize an implementation.

## Why this action comes first

The demonstrated failure is an Apply of notes after the frames changed and the tuple did not. The engine had already stored those notes’ velocities in `vel[]` and had dropped the PCM pointer. The program then asks the live pool to still match, and that question cannot see the bytes.

Native PCM ownership research, aimed at a revision counter or a scan, answers a post-completion identity problem A2J-A2 already found no mechanism for. If the owner accepts a snapshot, that research shrinks to one question: whether the frames stay mapped for a single `GA_RUN`. If the owner rejects a snapshot, further identity work does not have a verified tool, and deployment stays blocked on SI3. Doing the broad research before the choice spends the effort on the larger question.

Allocator research does not see a stale preview. Reset research does not choose the contract. Both stay on the roadmap and both still block a device claim. Capacity recovery has no patch to measure. Another dependency pass would repeat this audit.

The review text is `SNAPSHOT_SEMANTICS_PROPOSAL.md`. Approving it adopts a contract. It does not adopt firmware, and it does not close acquisition, reset, or the empty malloc lock.
