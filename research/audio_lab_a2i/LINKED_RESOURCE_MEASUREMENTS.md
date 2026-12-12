# A2I §12: linked resource measurements

| Image | SHA-256 (prefix) | Extension bytes | vs F6g | vs limit 63488 | Margin |
|---|---|---|---|---|---|
| F6g (A2H baseline) | `0aea6919…` | 63 256 | 0 | −232 | **+232** |
| F6i (A2I hardening) | `94e4a3da…` (see build md) | **63 468** | **+212** | −20 | **+20** |

Limit = F6g + prior margin = 63 256 + 232 = 63 488 (full 2 048 B reserve kept).

| Item | F6i |
|---|---|
| Codegen | C1 `irmerge` |
| Verifier tool | unchanged `30019d8d…` (standalone unicorn verify hung in this environment; byte-level build report produced; baseline F6g hash match used for I1) |
| Heap | Still one 1 256 B Audio Lab request; UI object +4 B (`dest_fp_hash`) |
| Stack | Hash loop locals only |
| C2 | Not used |
| Features | All eight labs retained |

Rejected alternative: full `gen_native_step[64]` snapshot (+372 B, margin **−140**).
