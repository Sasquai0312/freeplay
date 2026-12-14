# Acceptance gates

Execution classes: **UI** means a button on the booted prototype. **Fixture** means a harness write or an injected return, followed where noted by a real button. **Direct** means `call_fn`, which is not a UI test.

| Gate | Result | Class | Evidence |
|---|---|---|---|
| HJA01 Exact prototype provenance | PASS | Relink | Span 62,832 and the three A2J-H1 artifact hashes match |
| HJA02 Genesis UI workflow | PASS | UI | Menu to Genesis, lab Audio, Generate click. File open from `0x6019a90a` |
| HJA03 Valid record produces a preview | PASS | UI | 7 events, `prev.valid` 1, state Preview, caption Bottom: Apply |
| HJA04 Note, velocity, tick, and gate | PASS | UI | Ticks `step * 480`. Durations 240, 384, 120, and 480 read back. Native durations 30 and 60 read back |
| HJA05 Same-visit regeneration | PASS | UI | Second click and Shift+Click: 0 opens, identical events |
| HJA06 Analysis-configuration invalidation | PASS | UI, plus one tempo fixture write | Phrase, sensitivity, and tempo reject a mismatched record and accept a new matching record. Sample slot does not reopen the file |
| HJA07 Failed acquisition drops a stale preview | PARTIAL | UI plus injected read/close | Snapshot leaves `GA_DONE`. Bottom writes nothing. `prev.valid` stays 1 until Back |
| HJA08 Native Apply | PASS | UI | Empty 16, 32, and 64. Occupied step enters confirmation, then Replace |
| HJA09 Native readback | PASS | UI | Notes, velocities, durations, chord 0, and step activation match the preview |
| HJA10 Destination staleness | PASS | UI after fixture mutation | Bottom leaves `applied` at 0 and does not overwrite the mutation |
| HJA11 Recovery | PASS | UI after the existing fail poke | Restore undoes fail-4. Fail-7 sets the lock. A good record does not clear it |
| HJA12 Exit and reentry | PASS | UI | Leave cancels the snapshot and the preview binding. Reentry opens the file |
| HJA13 Project lifecycle | PARTIAL | UI | Exit is real. File > Open Project was not reached. Menu after leave re-entered Audio Lab |
| HJA14 Allocation failure | PARTIAL | Direct and injected | Heap-fits rejects an oversized request. Session malloc-null becomes Error and the next Generate works. `operator new` does not return. Read/close after a real FIL alloc frees the 592 bytes |
| HJA15 Retained-functionality regressions | PARTIAL | Static, plus the UI runs | `check_code` 0. PCM cooperative suites were not re-run and were not edited. Other-lab harnesses were not re-run |
| HJA16 Verifier and resource limits | PASS | Relink and `check_code` | Margin 656. Reserve 2,048. Ceiling unchanged. Verifier hash unchanged |
| HJA17 Deployment blockers | PASS | Record only | The open list is restated. None were closed by this offline run |

Helper-only calls are not in the UI rows above except where the class column says Direct or Fixture.
