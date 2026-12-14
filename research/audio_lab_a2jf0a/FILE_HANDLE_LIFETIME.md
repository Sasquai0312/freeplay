# File handle lifetime

The runs are controlled calls through `async_call`, with `Session.run_ms` advancing SysTick between them. They are not a stock UI gesture. `call_fn` alone did not complete an open while the stock `disk_read` body was active, because that path waits and this emulator does not finish the wait. The successful runs keep the emulator `disk_read` hook, which fills the buffer and returns.

## One handle across ticks

`/Samples/probe.wav` was opened once. The `FIL` stayed at `0x2004ced0`. Between reads the main loop ran for about 30 emulated milliseconds (one SysTick per 100,000 instructions). The word at `FIL+0x38` advanced only by the bytes `fw_file_read` returned: 0, 12, 44, 556, 1068, 2092, 2604, 3116, 3628, 4108, 4140. The concatenation of those returns is the file. A host delay was not used as the evidence. The call itself returned inside one emulated millisecond; the gap after the return is the native loop.

The wrapper is an ordinary heap block allocated by the harness (`0x80` bytes at `0x20048960`). It is not a UI object. Nothing in the idle main loop during those gaps cleared `+0x68`.

## Another file on the same thread

While the probe handle was open at position 1068, the harness opened `/Samples/aa_short.wav`, read 16 bytes (`RIFF` … `fmt `), and closed it. The probe `FIL` was still `0x2004ced0`, and the next probe read continued at 1068 and returned the next 1024 file bytes. One other open/read/close on the main thread did not invalidate this handle.

That is not a lock. No filesystem mutex was identified. Project save, project load, import, and export were not run while the handle was open. An unmount was not performed, because using the handle afterward would be the invalid-handle case this phase does not execute. A filesystem reset is the same unbound case.

## Content is not frozen

The position living in the `FIL` does not freeze the card. The trace shows the handle can be kept across idle ticks and across one other read-only open. It does not show what a writer does to the bytes behind that position. Replacement of the file, deletion, and card removal remain unresolved. A later acquisition still has to fail the pass on a short read, a read error, or a size change. This run did not produce those from real media.
