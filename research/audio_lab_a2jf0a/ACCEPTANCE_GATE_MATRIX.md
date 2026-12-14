# Acceptance gates

Static disassembly and the emulator hook are not hardware validation. Hardware stays NOT_TESTED wherever a gate would otherwise sound like a board result.

| Gate | Result | Evidence |
|---|---|---|
| F0A1 Baseline | PASS | `BASELINE_PROVENANCE.md`. A2J-F0 is `6ab278ddcc6b1a20d747831eb16280d74035118b`. Frozen image still absent. |
| F0A2 disk_read completion | PARTIAL | Success paths in `0x600c04c4` / `0x600c0f14` return only after the event wait, optional cache invalidate, and bounce copy. The event ISR was not found. The emulator never runs this body. A run with the hook removed did not finish an open in 50,000,000 instructions. |
| F0A3 Wrapper contract | PASS | Open 1/0, read count, short read, 0 at EOF, -1 on injected disk error, close 1, close of a cleared wrapper 0. `FIL` freed on those paths. |
| F0A4 Sequential reads | PASS | Controlled calls, not a UI workflow. Concatenated bytes matched the fixture for 512-style reads and for 1000-byte reads. |
| F0A5 Handle across ticks | PASS | Same `FIL` `0x2004ced0` across ~30 ms main-loop gaps and across one other open/read/close. Position at `+0x38` held. Emulator FatFs, not hardware. |
| F0A6 Buffer reuse | PARTIAL | Emulator: bytes matched at return, guards held, no write during the following 30 ms except the control store, same buffer reused. Stock DMA-after-interrupt is not shown. |
| F0A7 EOF and errors | PASS | Remainder 32 and 140, then 0. Missing open returns 0 and frees the `FIL`. Injected `disk_read` 4 returns -1 and leaves the `FIL` for close. |
| F0A8 Allocation | PASS | Eight 592-byte allocs and eight frees. No alloc during reads. Header bytes before the object recorded. Chunk rounding not claimed. Quiet-context only. |
| F0A9 Sequential WAV reader | PASS | Requirements in `SEQUENTIAL_WAV_READER_REQUIREMENTS.md`. No production parser. Native checker not used as the accept. |
| F0A10 Cancel contract | PASS | Specified from the measured close and error returns. Close does not cancel an in-flight `disk_read`. |
| F0A11 Resources | PARTIAL | 592-byte heap request measured. Executable size not measured. Recovery target written. |
| F0A12 Frozen baselines | PASS | No production edit, no link, no PPF. PRs #1–#4 unchanged. |
| F0A13 Blockers | PASS | Listed below. |

## Blockers this phase does not clear

- DTCM allocator concurrency and empty allocator locks
- Vectors 116, 128, and 129
- Early warm reset
- Persistent session pointer validity
- Millis rollover
- Long-uptime leakage
- Native destination invalidation across project transitions
- Physical storage behavior, including card removal and DMA completion
- Physical Audio Lab allocation
- P2 readiness

File acquisition adds a 592-byte DTCM allocation per open and a dependency on main-thread card reads. It does not remove the list above.

## Scenario classes

| ID | Class | Result |
|---|---|---|
| FR1–FR13 | Controlled native invocation on stock firmware, emulator `disk_read` | Returns and hashes in `SEQUENTIAL_READ_TRACE.tsv` |
| FR14 | Same, with one injected `disk_read` result 4 | `fw_file_read` returned -1, close freed the `FIL` |
| Stock USDHC body | Static only | Not executed successfully |
| UI workflow, unmount, card removal, project load while open | Unsupported | Not run |
