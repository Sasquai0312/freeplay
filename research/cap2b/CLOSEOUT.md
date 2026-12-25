# CAP2B closeout

**CAP2B_PARTIAL.** Isolated host and ARM qualification of a reconstructed CAP1 engine completed. Native live integration remains blocked. Stopped for owner review.

Accepting CAP2A2_PARTIAL was the authorization. The named baseline `b3b9ebdc8ea7d14f05b5749dbd48321aedbd39c1` is not in this repository or on the remote. Work started from FreePlay 1.0.1 `6f93f0fa4a29cd3d30a3b6b7265aff173a4bbf1e`.

## Decisions

| Gate | Decision | Basis |
|---|---|---|
| Original CAP1 suite identity | BLOCKED | The 40 original tests and their sources were never pushed. |
| Reconstructed CAP1 host contract | GO | 40 named reconstructed cases, 20,000 generated operations, and 128 boundary offsets passed. |
| Isolated ARM execution of that engine | GO | Unicorn digest matched the host. No allocator symbols. Stack high water 704 bytes. |
| Linking that engine into Play+ firmware | CONDITIONAL | The engine object is 2246 bytes of text. The production 1.0.1 image did not relink with clang 18.1.3, so cave and extension headroom were not remeasured. |
| Coordinated memory reservation | CONDITIONAL | The offline contract admits, refuses, rolls back, and releases without changing loaded samples or the arena and stream reserves. Firmware does not yet implement the link header. USB sample recording and capture cannot share the pool tail. |
| Native reader retirement | BLOCKED | Stop, inactivity, and pointer retention do not retire a reader. Audition can reuse a retained pointer. No native acknowledgement exists. |
| Sample-accurate bar sync | BLOCKED | Within-block offsets are unproved. Block observation can be off by up to 127 frames. |
| Block-quantized capture clock | CONDITIONAL | The rational clock publishes stable lengths, including 137 BPM. Native transport was not re-traced on the emulator. |
| Capture Lab Live integration | BLOCKED | Live replacement needs a native retirement acknowledgement. |
| Capture Lab Lite follow-on | CONDITIONAL | Quantized capture and KEEP can be specified against the reconstructed engine. Storage import latency is unmeasured. |
| D6 | BLOCKED | Unchanged. |
| P2 | BLOCKED | Unchanged. |

## What was preserved

- No production Capture Lab hooks.
- No firmware baseline edits.
- No flash, deploy, or hardware run.
- Arena reserve `0x10000` and stream reserve `0x130000` unchanged.
- Genesis H4, the desktop companion, and historical residuals were not modified.
- The 365 missing-frame streaming observation from CAP2A2 is preserved and was not remeasured.
- Stock firmware stayed private and out of Git.

## Reproduction

```
make -C research/cap1 test
clang -std=c11 -O2 -Iresearch/cap2b -o /tmp/test_reserve research/cap2b/test_reserve.c research/cap2b/reserve.c
clang -std=c11 -O2 -Iresearch/cap2b -o /tmp/test_reader research/cap2b/test_reader.c research/cap2b/reader.c
```

ARM harness build and Unicorn run are in `research/cap2b/run_arm.py` after the objects are linked with `research/cap2b/arm.ld`.
