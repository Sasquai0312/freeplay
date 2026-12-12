# C2-S WP5: binary safety comparison (C1 vs c2noj)

Evidence scope: **S** (link maps, production `check_code`, tbb counts). Not a runtime equivalence proof.

## Size / tables

| | C1 | c2noj |
|---|---|---|
| Ext bytes | 63 468 | 62 984 |
| tbb/tbh | 19 | **0** |
| Production `check_code` | **0 errors** | **0 errors** |
| emu_slice | 43/43 | 43/43 |

## Map / layout

Under `irint`, many per-TU `.text.*` sections disappear from the map as separate globals (internalize + DCE / inlining). Example: `.text.cfw_genesis_input` is a named section on C1 and absent as a standalone map symbol on c2noj while behaviour remains reachable through internalized call graph.

`-fno-jump-tables` expands switchy code (e.g. `.text.cfw_lfo_input` grows vs C1) but removes all `tbb`/`tbh` from the extension text surveyed.

## Indirect branches / externals

- Primary C2-R residual (`tbb` sizing under production verify) is **eliminated** on c2noj by construction (zero tables).
- Experimental `cmp.w` verifier recognition was **not** used.
- No new allocator API surface introduced; stock `_malloc_r` / empty locks unchanged (device concurrency still BLOCKED at A2I level — out of C2-S scope).

## Stack / heap

- No new persistent heap objects from the flag.
- Stack impact: switch lowering may increase frame size in formerly table-driven functions; not quantified beyond linked size. No stack-overflow evidence in emu_slice / Apply runs.

## Harness note

Audio analysis symbols may be internalized under irint. For Native Apply automation, a research-only `gc_keep` rebuild (`c2noj_keep`, 63 056 B) restores named symbols for hooks. That variant is for testability, not required for the capacity claim of **62 984 B**.
