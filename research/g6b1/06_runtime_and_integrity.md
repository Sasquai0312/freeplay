# Runtime and integrity

## Snapshot and stack frames

`gen_native_step` is 8 bytes. `gen_snap` is 528 bytes (16-byte header plus 64 steps). `do_apply` keeps that snapshot as a local. Its prologue is `sub.w sp, sp, #0x24c` (588), the same subtract G6B measured. `do_generate` is still `subw sp, sp, #0x43c`. `genesis_midi_apply_ex` is `sub.w sp, sp, #0x26c` (620). G6B's apply frame was `0x254`. The extra 24 bytes are the gate's locals, including the unused stack snapshot the function still reserves when the caller passes one.

During Apply both frames are live. The two subtracts are 1,208 bytes before the register saves. The emulator samples below are observations of one preview, not a measurement of physical stack headroom. Physical stack and heap headroom remain unknown.

## Heap and the UI object

The production runtime probe (12/12) read the extension header as magic `0x58574643`, length 60,404. The first Genesis open allocated one 3,200-byte object at `0x2004d670`. One hundred open, generate, cancel, and close cycles on that image kept the same pointer and the same single 3,200-byte object. Those cycles were the three Evolution labs, 34 Turing, 33 Markov, and 33 Mutate. The chord UI suite walks all seven labs, including Chords, in its own hundred cycles. Cave and static CFW RAM were not given new objects.

## Emulator stack sample

The same probe sampled the stack during a Turing preview and a Mutation preview. Both samples entered at `0x2005fef0`, reached a minimum of `0x2005f6a0` (a drop of 2,128 bytes), and stopped 2,400 bytes below the reset value, at `0x6019a68c`. That is the same sample point G6B recorded. It is one preview on the emulator. Physical stack and heap headroom remain unknown.

The probe also confirmed the edit lock was released after a restore error (0 to 0) and that fail-at 7 sets the recovery lock and clears the one-shot diagnostic poke.

## Integrity

Both images were linked with `CFW_SKIP_LLD=1` and clang 18.1.3 `-Oz` for `thumbv7em-none-eabihf`, Cortex-M7, hard float. `ld.lld` was not run.

| Check | Production | Diagnostic |
|---|---|---|
| Verifier | PASS | PASS |
| Emulated end-to-end | 43/43 | 43/43 |
| Bytes outside cave and hooks | 0 | 0 |
| Cave | `0x6018ca40..0x60190866` | same |
| Extension | `0x60190b00..0x6019f6f4` | `0x60190b00..0x6019fa34` |
| Version string in the image | `1.3.0-FreePlay0.2g` | same |

The diagnostic extension is 61,236 bytes, 832 above production, which is the same diagnostic-keep gap G6B reported. `genesis_diag_chord_apply` is in the diagnostic link map and absent from the production link map.

Stock input remains `PlayPlus_v1.3.0.ppf`, 4,098,017 bytes, SHA-256 `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876`. The on-disk Alpha 1 file still hashes to `777461547a86d635c1c1d4bd7dafd01c4e406089cd2d53083a266768269bfdc0` (4,255,906 bytes). The 0.2f image and the G6B diagnostic image are the private Drive artifacts recorded in `research/g6b/11_candidate_manifest.md`. They were not rewritten.
