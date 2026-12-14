# VERIFIER_COMPATIBILITY — A2J-H1G2

## Production allowlist (unchanged)

`build.py` / `verify.py` confine differences to:

- cave / extension bytes,
- declared fixed sections,
- hook words (4 bytes each),
- including `kind: bl` retargets after `expect` callee check.

## Candidate B fit

| Item | Compatible? |
|---|---|
| Hook form | Yes — `kind: bl`, `addr: 0x600303a0`, `expect: 0x6015091c`, `symbol: <stub>` |
| Stock bytes at site | `20f1bcfa` verified as BL to `0x6015091c` |
| New patch kind | **Not required** |
| `.bss` table edit | **Not used** (would be incompatible) |
| Linker writable/bss in ext | **Not required** |
| RAM permission expansion | **Not required** |
| Verifier weakening | **Not required** |
| Executable ceiling | Stub must fit remaining margin (see resources); no ceiling policy change |

## Explicit non-modifications this phase

Production verifier, linker restrictions, target RAM permissions, stock patch allowlists, and executable ceiling were **not** modified.

## Gate HG2-11

**PASS** — Candidate B maps onto existing `kind: bl` without verifier weakening. (Implementation still unauthorized.)
