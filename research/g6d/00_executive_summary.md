# G6D executive summary

Primary decision: `READY_FOR_TARGETED_OWNER_RETEST`.

This phase is the G6D supplemental that was given for the hardware-validated `1.3.0-FreePlay0.2g` image. No earlier G6D document set is in the repository. The supplemental is the requirement set for this phase. G7A was not started. No hardware was flashed. The frozen 0.2e, 0.2f, and 0.2g images were not overwritten.

Two corrections landed in `1.3.0-FreePlay0.2h`.

The Chord lab can take its root and scale from the Play+ project, or keep an independent Genesis scale. When the Play+ scale filter is on, a chord whose voices do not fit the project scale is refused before preview and again before Apply. The toast is `Scale mismatch`. The project root, scale, and filter are not written. Chord qualities are not substituted.

Seed edits accelerate with the gap between encoder events. Slow motion steps by 1. Faster motion steps by 10, 100, or 1000. The step returns to 1 after a pause or a direction change. The change applies only while Seed is the selected parameter. Shift+encoder still changes parameter. Generate and Regenerate are unchanged. The seed domain remains 0 through 65535.

`NATIVE_MAJOR_CHORD_PLAYBACK_HARDWARE_VERIFIED` stays the 0.2e observation: root C4, native Major id 3, notes 60, 64, and 67 together. Playback of this image's other chord qualities is still an owner check. The 0.2g rule about locked velocity 7600 is unchanged: Apply refuses a destination it cannot restore, with the toast `Can't restore`.

| Item | Result |
|---|---|
| Version | `1.3.0-FreePlay0.2h` |
| Production image | 4,270,359 bytes, SHA-256 `b2150cebc8d5744bbcaaa280301ed550c9d66a5db8abb18e874fe0a1334c9121` |
| Diagnostic image | 4,272,699 bytes, SHA-256 `d6ab7e64f2486982bc70e1e1b1309bfb48e9ea1c70bc93a4cfd4f17905bce0fd` |
| Production extension | 61,276 of 65,536. Free 4,260. Growth from 0.2g: 872 |
| Reserve | 2,048 bytes remain. Feature budget 2,212 |
| Diagnostic extension | 62,108 of 65,536. Free 3,428. Same 872-byte growth |
| Cave | 15,910 of 16,384. Free 474 |
| Static CFW RAM | 256 of 256 |
| UI object | 3,208 bytes on the heap |
| Verifier | PASS on both images. Emulated tests 43/43. No changed bytes outside the cave and the hooks |
| Base | `1feae32` on `cursor/g6b1-transaction-and-size-hardening` |

The images are build products. They are not committed. Rebuilding this commit with `cfw/tools/build.py` produces the production image. `CFW_DIAG=1` produces the diagnostic image.

Emulator coverage on both images: `research/g6d/diagnostics/g6d_scale_seed.py` passed 44/44. The diagnostic chord transaction suite passed 45/45. Portable Genesis host tests passed. The production preflight passed its heap, cycle, and stack checks. Its single edit-lock sample is described in `10_seed_navigation.md`.
