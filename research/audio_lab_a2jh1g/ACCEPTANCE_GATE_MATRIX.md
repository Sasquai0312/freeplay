# Acceptance gates

Stopping condition **B**: a concrete retained-pointer defect is established (early warm-reset miss on the hybrid image). Authentic AIRCR remains unsupported (C).

| Gate | Result | Class | Evidence |
|---|---|---|---|
| HG01 Baseline provenance | PASS | hash compare | Container `3840fb65…`. Span 62,856. `repo_head` A2J-H1F1 |
| HG02 Historical reset evidence reconciled | PASS | review | A2G incomplete “always clears” superseded by A2H/A2I early miss; hybrid leaves detector unchanged |
| HG03 Persistent-state ownership mapped | PASS | source + addresses | `PERSISTENT_STATE_OWNERSHIP.tsv` |
| HG04 Native initialization sequence | PASS | trace | `.bss` clear `0x60030392` → first check ~1951 ms → pages/Genesis |
| HG05 Reset mechanism qualified | PASS | emulator limits | Synthetic model supported; AIRCR BLOCKED |
| HG06 Cold-start behavior | PASS | cold_start | HG1/HG12 Generate valid |
| HG07 Warm-reset behavior | PASS | synthetic_warm_reset | Detect vs early miss first-write split |
| HG08 Early-reset behavior | PASS | synthetic_warm_reset | Short alive miss at `0x6018f93e` |
| HG09 Persistent pointer lifetime | PASS | synthetic_retained_memory | Owners not cleared on miss while allocator rebuilt |
| HG10 Snapshot and preview retirement | PASS | leave + synthetic | Leave retires; miss does not run leave retirement |
| HG11 Recovery-state lifecycle | PARTIAL | synthetic + limitation | Recovery is heap UI; reset policy undefined; HG7 confirm NOT_TESTED |
| HG12 Post-reset functionality | PARTIAL | cold_start after characterization | HG12 works; in-process post-warm UI not driven; mid-acquisition NOT_TESTED |
| HG13 Timer-dependent initialization | PASS | inventory | `alive_ms` / `mod_live` / wrap dependency recorded; rollover not executed |
| HG14 Corrective implications | PASS | proposal only | Handshake with stock-cleared word; not linked |
| HG15 Implementation and allocator unchanged | PASS | hash compare | No source edit; no allocator patch; container shredded |
| HG16 Independent blockers preserved | PASS | preserved | See `REMAINING_DEPLOYMENT_BLOCKERS.md` |
