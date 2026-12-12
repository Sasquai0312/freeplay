# C2-A WP1: c2noj vs c2noj_keep differentiation

## Shared configuration (identical)

| Dimension | Value |
|---|---|
| Source tip | A2I F6 integration @ `2e400d50…` + C2-S tooling lineage |
| Codegen | **`irint`** (LLVM bitcode merge + internalize + globaldce; A2F `f1_build_ir_codegen.patch`) |
| Extra CFLAGS | **global `-fno-jump-tables`** on C→bitcode **and** final IR→object (`CFW_EXT_CFLAGS`) |
| Audio Lab / Genesis patches | Same A2I hardening + UI + rhythm S1 sources |
| Toolchain | Ubuntu Clang **18.1.3** |
| Linker / cave | Same Play+ 1.3.0 target cave; `CFW_SKIP_LLD=1` |
| Production `verify.py` | Unchanged (`30019d8d…`); no experimental `cmp.w` |

## Sole intentional difference

| | **c2noj** | **c2noj_keep** |
|---|---|---|
| `target.json` `gc_keep` | Stock / A2I set only | Stock set **plus** five Audio Lab analysis symbols |
| Extra kept symbols | — | `genesis_audio_begin`, `genesis_audio_step`, `genesis_audio_cancel`, `genesis_audio_get`, `genesis_audio_source_matches` |
| Linked ext size | **62 984 B** (margin **+504**) | **63 056 B** (margin **+432**) |
| Δ | reference | **+72 B** |
| Named map symbols for those five | **Absent** (internalized under irint) | **Present** |
| tbb/tbh | **0** | **0** |

## Why +72 bytes

Under `irint`, internalize + DCE may drop or fold global names. Adding the five `genesis_audio_*` names to `gc_keep` forces them to remain linkable globals (and retains their standalone `.text.*` sections in the map). That prevents some internalization/folding benefit and costs **72 B** of extension span versus pure c2noj. Source C, optimization level, and `-fno-jump-tables` scope are otherwise the same.

## Behavioural / safety implications

- **On-device product path:** UI and Apply call these functions through the internal call graph. Named export is **not** required for Audio Lab runtime behaviour.
- **Offline harness:** Native Apply pacing hooks `genesis_audio_step` by symbol. Without `gc_keep`, the soft-bind harness skips that hook (`syms.get`); production Apply still runs via UI. Soft-bind must be validated empirically (WP2) — do **not** assume equivalence a priori.
- **Safety surface:** `gc_keep` does not add allocator APIs, verifier exemptions, or diagnostic UI. It only preserves symbol visibility for testability / optional external binding.
- **Capacity:** c2noj is strictly smaller; capacity remains subordinate to verified safety (WP3).

## Non-equivalence statement

The candidates are **not** binary-identical and are **not** assumed behaviourally equivalent until WP2 parity evidence is recorded for both.
