# Regression results

The production image is `/tmp` `PlayPlus_FreePlay_01.ppf`, 4,267,913 bytes, SHA-256 `6b4ce1ae…3af3`. The diagnostic image is the twin at 4,270,253 bytes, SHA-256 `0e9b351f…9ae4`. Host suites ran on the same sources. Assertions already in the suites were left in place. Where a fresh pad toggle now stores locked velocity 7600, the G3A and G3C setup writes velocity 100 before the scenario that expects a write or a −11 recovery injection. That write happens only when the locked value is above 127.

## New velocity and transaction cases

Diagnostic image, `chord_native.py` without `--ui`: 45/45, exit 0.

| Required case | Result |
|---|---|
| Stock toggle velocity 7600, lock bit set, raw `b0 1d` | V1, V3 pass |
| Velocity 0, 1, 100, 127 | V2 pass |
| Unlock hides velocity, relock stores 100 | V3 pass |
| `setParam(0, 7600)` stores 127 | V4 and case 7b pass |
| Apply of a 7600 step returns −13 and the bytes match | V5, case 7b pass |
| Same rejection at live length 16 step 0, 32 step 31, and 64 step 63 | V5 length pass |
| Mixed span, one restorable step and one 7600 step, neither changes | V6 pass, rc −13 |
| Chord-bearing destination with velocity 90, injected readback, bytes match | V7 pass, rc −6 (`GEN_MIDI_ERR_INTERNAL`), not −13 |
| Fail after note, after velocity, after chord | V9, V10, V11 pass, rc −6, destination matches |
| Fail during readback and at a page edge | cases 23 and 24 pass |
| Unrelated track occupancy unchanged | V14 and case 27 pass |
| Live 32 and 64 page-boundary writes, one past the end rejected | pass |

Injected failures that restore cleanly return −6. They do not set the recovery lock. Fail-at 7, which returns −11, is the recovery-lock case and is covered by the UI run below.

## Production chord UI

`chord_native.py --ui` on the production image: 24/24, exit 0.

- Preview writes nothing. Cancel leaves the track. Exact Apply matches the preview chords.
- Occupied Empty-only offers replace. Cancel returns to preview. Confirmed replace writes.
- Mutate on a chord-bearing phrase toasts the existing restriction and leaves the steps (case 29).
- Melody leaves an occupied chord and writes locked None on cleared steps (case 28).
- One hundred open / generate / switch / cancel / close cycles visited labs 0 through 6, including Chords. Recovery stayed clear. The Evolution tail was unchanged.
- Turing and Markov Apply onto steps whose velocity is 7600 toast `Can't restore`, leave the step bytes, leave recovery clear, and leave the Evolution tail at the preview value (V15, V16, V17). State after the refused confirm is preview (`st` 1).
- Fail-at 7 on a restorable empty track sets recovery, clears the poke, keeps the lock across a lab change, Shift+Back, and a menu close/reopen, and blocks another Apply (case 26).

Menu re-entry is that hundred-cycle close/reopen plus case 26's reopen. Lab+ for all seven labs, and the wrap back to Melody, is the interaction suite below.

## Final-image suites

| Suite | Image | Result |
|---|---|---|
| Portable Genesis, Evolution, Evolution session | host | pass. `sizeof gen_evo` 1096 |
| GCC ASan and UBSan (`make host-asan`) | host | pass |
| Thumb fields (`TestThumbFields`) | host | 3/3 |
| Firmware verifier | production | PASS, emulated 43/43 |
| Firmware verifier | diagnostic | PASS, emulated 43/43 |
| G3A integrate | diagnostic | 42/42 |
| G3B UI | production | 17/17 |
| G3C end to end | diagnostic | 43/43, including `fail during_restore` rc −11 |
| G5A length | diagnostic | 60/60 |
| Screen | production | 23/23 |
| Tap | production | 6/6 |
| Slicer | production | 38/38 |
| MIDI mono | production | 6/6 |
| G5C.2 interaction | production | 84/84, seven Lab+ paths and wrap to Melody |
| G5C.3 runtime | production | 12/12 |

G3A, G3C, and G5A were rerun on this diagnostic image after `param_visible` changed. The interaction, screen, tap, slicer, MIDI, and runtime suites ran on this production image.

## Not run

- Clang ASan. The Clang ASan runtime is not installed here. GCC ASan and UBSan ran instead.
- The rest of `cfw/tests/test_tools.py`. It needs `stock_firmware/PolyendPlay_v1.6.0.ppf`, which is not in the tree. Only `TestThumbFields` ran.
- Physical stack and heap headroom. The emulator samples are in `06_runtime_and_integrity.md`.
- A card install. No hardware was flashed.
