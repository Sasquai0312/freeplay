# C2-R: linked resource measurements (A2I tip)

Toolchain: Clang/LLVM 18.1.3. Production `verify.py` unchanged (`30019d8d…`). All research `.ppf` shredded.

| Image | Codegen | Ext bytes | vs A2I C1 | Margin vs 63 488 cap* | Production code-check notes |
|---|---|---|---|---|---|
| F6 A2I C1 (frozen) | irmerge | **63 468** | 0 | **+20** | Hash `6caa65a6…` matches A2I F6i |
| F6 A2I C2 research | irint | **62 648** | **−820** | **+840** | LFO `tbb` sites use plain `cmp` (sizable); full emu verify hung in env |
| F0/G6D C2 (A2F repro) | irint | **59 704** | n/a | — | FAIL `tbb` @ `0x601959e6` (`cmp.w` not tracked) |

\*Cap = F6g 63 256 + 232 feature margin with full 2 048 B reserve kept (= 63 488).

## Goals

| Goal | Result |
|---|---|
| Prefer ≥512 B additional feature margin vs C1 | **Met numerically** (+820 B) **if** C2 were verifier-accepted — **not authorized** |
| Unchanged production verifier accepts C2 | **Not established** for shipping (F1int fails; F6int full verify incomplete offline) |
| C2 adoption | **Not done** |

## Rejected / deferred alternatives

| Alternative | Note |
|---|---|
| `-fno-jump-tables` (A2F) | Larger image |
| Production `verify.py` edit | Forbidden; experimental tool only under `tools/experimental_verify_tbb.py` |
