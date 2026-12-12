# Recommended P1A-S entry conditions

Enter P1A-S (diagnostic safety follow-on) only when all of the following hold:

1. **C2-A baseline acknowledged** — offline development uses `c2noj_keep` (this closeout); C1 still available as reference.
2. **Toast path remains rejected** for proven allocation-free diagnostics (FLUSH → dirty type-7 → `_malloc_r`).
3. **Preferred diagnostic output** continues to prefer Genesis on-panel `text_f` (or LED-only) over toast — design only until separately authorized.
4. **No packaging / flash** until a later explicit packaging gate clears; diagnostic packaging stays **BLOCKED**.
5. **P2 remains BLOCKED**; no device allocation concurrency claim from C2-A.
6. **Production verifier** stays unmodified; no `cmp.w` experiment.
7. Any P1A-S implementation work requires **separate owner authorization** beyond this C2-A closeout.
