# C2-R: reproduction of the A2F C2 / `cfw_lfo_input` verifier failure

## Compiler / toolchain

| Item | Value |
|---|---|
| Clang / LLVM | Ubuntu 18.1.3 |
| Mode | `CFW_EXT_CODEGEN=irint` (merged IR + `internalize` + `globaldce`) |
| Patch | `research/audio_lab_a2f/src/patches/f1_build_ir_codegen.patch` |
| Production verifier | `cfw/tools/verify.py` SHA-256 `30019d8d…` (**unchanged**) |
| Historical image | A2F F1int, SHA-256 `9f0dd602…64c7`, ext **59 704 B** |

## Failure

```
ERROR: 0x601959e6: tbb table could not be sized
verification FAILED
```

Site: `cfw_lfo_input` @ `0x60195879` (F1int map).

## Disassembly (Thumb)

```
0x601959de: cmp.w    sl, #4
0x601959e2: bhi      #0x601959c4          ; reject index > 4
0x601959e4: movs     r5, #1
0x601959e6: tbb      [pc, sl]             ; FAIL site
; table at 0x601959ea: 04 a7 03 03 86
```

Index register `sl` is bounded to `{0..4}` by `cmp.w` + unsigned `bhi` before the `tbb`.

## Why production `verify.py` fails

`sweep()` only records bounds from Capstone mnemonic **`cmp`**, not **`cmp.w`**:

```python
if i.mnemonic == 'cmp' and ...
```

Capstone emits `cmp.w` for this wide compare, so `last_cmp['sl']` is unset, the heuristic fallback cannot size the table (`end <= t0`), and the check fail-closes.

**Conclusion:** this specific rejection is a **verifier limitation** relative to a present, correct index bound — not evidence that the jump table is malformed. Separately, table targets were validated (see `JUMP_TABLE_VALIDATION.md`).

## What this does *not* prove

- That all C2 output is safe.
- That adopting C2 is authorized.
- That an experimental verifier extension is production-ready.

Production `verify.py` must stay unchanged. Experimental research tooling lives only under `research/audio_lab_c2r/tools/`.
