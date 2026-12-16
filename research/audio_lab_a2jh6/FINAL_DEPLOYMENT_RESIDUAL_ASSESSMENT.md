# Genesis Audio Lab · Final deployment residual assessment

**A2JH6_RESTRICTED_DIAGNOSTIC_PLANNING_FEASIBILITY_SUPPORTED**

**P2 remains BLOCKED.** The frozen PlayPlus 1.3.0 prototype has met its offline acceptance contract. A separate review of how to observe it safely would be useful. There is no basis yet to package it, put it on an owner device, use it routinely or release it. No campaign was designed or executed in this assessment.

## Basis for the decision

The owner-reported physical baseline is **1.3.0-FreePlay0.2g**. The experimental eighth lab accepts an externally analyzed rhythm file, generates a preview and can write native steps through Apply. The seven existing labs remain. The new path reads an 80-byte GAR1 record and probes for an extra byte. It avoids the older repeated PCM reads and reuses an eligible snapshot in the same visit. That reduces exposure to storage and allocation. Each fresh acquisition still relies on stock heap and storage behavior [N05, N08, S16, S17].

The source of record is H5B commit `521c339dbc28e4ac5fc234515cf01f2c1e4e73c4` on [PR #29](https://github.com/Sasquai0312/freeplay/pull/29), stacked on H5A `0091111299f2f88efc744ed0d4ae8fe5ed4cf343`. H6 branched from that exact H5B commit. The H4 image SHA-256 remains `6042e06212d80a15fea20c40223542da7511d856307c3ed6e85b68cfb99c5524`. H6 rechecked existing artifacts without rebuilding or running firmware [S01, S36, S39].

| Evidence | Finding |
|---|---|
| Offline acceptance | **119/119 PASS**. H5B changed only H5-A16. The other 118 rows match H5A byte for byte. No new phase reruns are counted [S02, S33]. |
| Mod | **64/64** original checks across seven isolated groups. The optimized getter was inlined. Native output stores and Matrix reads substantiate the original idle comparison. MIDI row 6 reached Scales. Row 7 reached the intended CC Mapping and passed all seven CC checks [C03]. |
| Production verification | **43/43** in the completed build verification. The interrupted duplicate standalone invocation remains incomplete. No second success is counted [S04]. |
| Resource limits | 62,856 B extension of 63,488 B, 632 B margin, 15,930 B cave used, 454 B remaining, 2,048 B protected reserve and 256 B CFW RAM. No unexpected stock differences or TBB/TBH. No allowance for instrumentation assumed [S04, S31]. |
| H6 | **16/16 assessment gates PASS**. The [register](CONSOLIDATED_RESIDUAL_REGISTER.tsv) contains 36 records. Seven narrow controls have qualifying evidence. **29 remain open**, including 18 explicitly assigned to retain as deployment blockers [I36–I38]. |

## The three highest-consequence uncertainties

**1. Heap failure and interleaving.** On the observed main-loop path the recoverable 84-byte session uses a 92-byte chunk. The native file object needs 600 contiguous bytes for a 592-byte request. Its conservative preflight demonstrably avoided open on refusal. The stock failure route after an injected null entered a nonreturning branch with the boot flag set. No organic exhaustion on hardware was demonstrated. The locks are empty, inspection does not reserve space, and there is no proof that the indirect paths behind exceptions 116, 128 and 129 cannot allocate or free. Audio Lab increases use of this shared facility without adding a demonstrated concurrency mechanism [V10, C10, S11–S13, C14]. A clean capacity reading cannot rule out a later collision.

**2. Storage completion and persistence.** Logical stack destinations receive the record and trailing probe. The observed disk arguments were filesystem and FIL sector windows. The emulator substitutes a memory fill at the disk boundary. Disassembled stock success paths wait for events and contain conditional cache and bounce logic. The completion producer, last actual controller access, coherence, abort and timeout termination remain unresolved. A late write after a returning close could reach reused memory. That consequence is hypothetical. A missing file or controlled failure does not exercise removal or competing writers. Even a valid GAR can represent the wrong export. Actual data loss has not been established [C15, S16–S19, U20].

**3. Restart and recovery.** Startup through 0x600303a0 clears the exact CFW window and continues through 0x6015091c. Controlled rollover now preserves the same owner chain and recovery lock. A restart that rebuilt the heap while retaining layout and skipping the wrapper could leave a stale owner chain. No concrete bypass was established. Authentic AIRCR, rear reset, interruption during acquisition and a durable cross-reset policy remain open. Leave, project replacement and wrap all differ from a fresh allocator lifetime [Y23, Y26, C29, H29, N07].

## What could be lost

On returning acquisition failure, the previous preview is ineligible. The corrected error screen consumes encoder input. Occupied replacement is confirmed, stale destination changes are refused in the covered cases, and a controlled recoverable write restored its original digest and outside sentinel. The separate failed-restore control left committed notes behind a lock. That lock prevents a further Apply in the same lifetime. It does not certify the saved project or reconstruct a previous transaction after reset [N09, N30, C06–C08].

A disposable project limits the value of intentional edits. It cannot contain heap corruption, shared media damage or an unresponsive boot. The owner previously restored 0.2g and confirmed the existing seven labs. H6 independently located matching local stock and rollback files. The original rollback card hash was never supplied. Current backups, device identity, restoration capability and an applicable emergency route remain unverified [O32, S39, U37].

Offline readback establishes pattern state, not transmitted notes. Note release, transport timing, sample and synth playback, real Mod processing and project durability require physical evidence. No H4 musical regression on hardware is confirmed or excluded [N05, C03, U30].

## Why the decision stops at planning

There is a bounded set of useful questions that passive evidence might answer. Audible output, timestamped MIDI and ordinary control behavior could expose failure without deliberately provoking a resource shortage or controller fault. Internal execution context, final DMA access and restart provenance may require observability that is unavailable or itself disruptive. A design review can identify that limit and reject an infeasible campaign before exposing the device. More undirected emulator runs would not settle these physical questions [I13, I19, I25, I38].

| Level | Disposition |
|---|---|
| Offline prototype acceptance | Preserved |
| Restricted diagnostic design | Eligible for a separate request only |
| Diagnostic packaging | Blocked |
| Physical diagnostic execution | Blocked |
| Ordinary physical use | Blocked |
| Production or public release | Blocked |

A credible future request to execute would require independently verified candidate identity, current restorable SD and project backups, isolation of all valuable data and downstream outputs, credible ordinary and emergency recovery, trustworthy evidence collection, stop authority and an incident escalation owner. An unknown image, unresponsive controls, unexpected write, wrong output, recovery lock or untrustworthy measurement precludes progression. No deliberate heap exhaustion, media removal, forced fault or active-reset challenge is justified as an initial observation [I37, I38].

The following decisions remain in force.

- `STOCK_ALLOCATOR_RESIDUAL_DEFERRED_NOT_WAIVED`
- `STOCK_STORAGE_COMPLETION_RESIDUAL_DEFERRED_NOT_WAIVED`
- `RESET_HANDLER_BYPASS_RESIDUAL_DEFERRED_NOT_WAIVED`

**One immediate next action.** Request separate owner authorization to design a restricted, observation-only diagnostic campaign.

No firmware change, diagnostic image, device access, flash, production merge or A2J-S1/B/C activity occurred. Stop for owner review. See the [evidence key](EVIDENCE_INDEX.md), [assessment gates](ACCEPTANCE_GATE_MATRIX.md), [decision boundaries](DEPLOYMENT_DECISION_MATRIX.md) and [owner safeguards](OWNER_PROTECTION_PREREQUISITES.md).
