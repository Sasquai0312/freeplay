# C2-R: reproduction of the A2F C2 / `cfw_lfo_input` verifier failure

## Compiler / toolchain

| Item | Value |
|---|---|
| Clang / LLVM | Ubuntu **18.1.3** |
| Capstone / Unicorn | 5.0.7 / 2.1.4 |
| Mode | `CFW_EXT_CODEGEN=irint` (merged IR + `internalize` + `globaldce`) |
| Patch | `research/audio_lab_a2f/src/patches/f1_build_ir_codegen.patch` |
| Production verifier | `cfw/tools/verify.py` SHA-256 `30019d8d…` (**unchanged**) |
| Historical / rebuilt image | A2F F1int, SHA-256 `9f0dd602…64c7`, ext **59 704 B** (rebuild matched) |
| Failed rule | `verify.sweep` TBB sizing when `last_cmp` misses the index bound |

## Failure

```
ERROR: 0x601959e6: tbb table could not be sized
verification FAILED
```

Site: `cfw_lfo_input` @ `0x60195879` / section `0x60195878` size `0x22a0` (F1int map).
Reproduced by calling production `sweep()` on `.text.cfw_lfo_input` alone (object VMA + reconstructed PPF bytes). Evidence: `/tmp/c2r-build/evidence/F1int_tbb_sweep_repro.txt`.

## Disassembly (Thumb)

```
0x601959de: cmp.w    sl, #4
0x601959e2: bhi      #0x601959c4          ; reject index > 4
0x601959e4: movs     r5, #1
0x601959e6: tbb      [pc, sl]             ; FAIL site
; table at 0x601959ea: 04 a7 03 03 86   then pad 00 before case code
```

Index register `sl` is bounded to `{0..4}` by `cmp.w` + unsigned `bhi` before the `tbb`.

Heuristic path (no `last_cmp['sl']`) reads past the five real entries into pad `0x00` → target `t0` → `end <= t0` → FAIL.

## Why production `verify.py` fails

`sweep()` only records bounds from Capstone mnemonic **`cmp`**, not **`cmp.w`**:

```python
if i.mnemonic == 'cmp' and ...
```

Capstone emits `cmp.w` for this wide compare, so `last_cmp['sl']` is unset.

Experimental research helper (`tools/experimental_verify_tbb.py`) that also tracks `cmp.w` sizes the table as `(4+1)` bytes and reports **no errors** on this function — confirming the production miss.

**Conclusion:** this specific rejection is a **verifier limitation** relative to a present, correct index bound — not evidence that the jump table is malformed. Table targets were validated independently (`JUMP_TABLE_VALIDATION.md`).

## A2I F6-class note

On A2I F6 + `irint`, `cfw_lfo_input` is smaller (`0xf70`) and production tbb sweep across all 18 jump-table sites **PASS**es (no unsized tbb). F1-class failure is therefore configuration-specific codegen shape, not a universal C2 poison.

## What this does *not* prove

- That all C2 output is safe.
- That adopting C2 is authorized.
- That an experimental verifier extension is production-ready.

Production `verify.py` must stay unchanged. Experimental research tooling lives only under `research/audio_lab_c2r/tools/`.
