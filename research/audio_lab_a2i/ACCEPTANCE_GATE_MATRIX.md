# A2I acceptance gates

Evidence: S static, E emulator, H host. No device evidence for hardening behaviour.

| Gate | Result | Scope | Notes |
|---|---|---|---|
| I1 Frozen baseline | **PASS** | E, H | F6g rebuild SHA `0aea6919…` matches A2H/A2G. Standalone `verify.py` unicorn stage hung here; hash identity + prior A2H 43/43 cited |
| I2 Interrupt reachability | **PARTIAL** | S | 4 sites remain; see `REMAINING_INTERRUPT_REACHABILITY.md` |
| I3 Allocator concurrency | **BLOCKED** | S | Unchanged; device allocation gate BLOCKED |
| I4 Destination staleness | **PASS** | E | Full-field FNV fingerprint; collision residual disclosed |
| I5 Source-to-preview binding | **PASS** | E | `genesis_audio_source_matches` at Apply |
| I6 Sample identity/lifetime | **PARTIAL** | E, S | Bound Apply; ABA not excluded; project/background NOT_TESTED |
| I7 Early warm-reset safety | **PARTIAL** | E, S | Gap confirmed as residual risk / deployment blocker |
| I8 Rollover disposition | **PASS (deferred)** | E, S | Provisionally deferred; not classified fixed |
| I9 Executable placement | **PASS** | S | 63 468 B, +20 B margin, reserve intact |
| I10 Regressions | **PASS (targeted)** | E | Hardening suite 49/49 (`stale_note_only`, `source_changed_after_preview`, `stale_destination`, `l16_edges`, `policy_replace`, `isolation`). Full 27-case suite still running at closeout |

## Decisions

| Decision | Value |
|---|---|
| Hardening | **`AUDIO_LAB_FINAL_OFFLINE_HARDENING_PARTIAL`** (I2/I3/I6/I7 open; I4/I5/I9 landed) |
| Readiness (shared with P1A) | See P1A / overall: physical diagnostic packaging still not authorised by A2I alone |
