# Evidence index

## This phase

| Item | Value |
|---|---|
| Harness | `research/audio_lab_a2jf0a/tools/a2jf0a_read.py` |
| Harness SHA-256 | `64085dd2143023204ec967745e795595a38eee5ae99a8b4efb39ddb3f6b56bae` |
| Trace | `research/audio_lab_a2jf0a/results/read_trace.json` |
| Trace SHA-256 | `8c109bdd6ada3281e51131e11be583ec7d013985b985ded2bcce5ee1f25f252d` |
| Read table | `SEQUENTIAL_READ_TRACE.tsv` |
| Allocation table | `ALLOCATION_AND_CLEANUP_TRACE.tsv` |
| Fixture | `/Samples/probe.wav`, 4140 bytes |
| Fixture SHA-256 | `a647078cd29501962b775d6b5c2a039358d24ab81b51d6db09a53e5774a5ef9d` |
| Card copy | `/tmp/a2jf0a-vplay/sd.img` from `/tmp/a2js0c-vplay/sd.img` |
| Snapshot | `/tmp/a2js0c-vplay/stock.boot.snap` |
| Parent | `6ab278ddcc6b1a20d747831eb16280d74035118b` |

The trace's emulated clock runs from 23000 ms (the stock snapshot) through about 23741 ms. Wall time for the successful run was a few seconds. IPSR was 0 throughout. Execution class is controlled `async_call`, with `run_ms` between reads.

## Addresses

| Site | Address |
|---|---|
| `fw_file_open` / `read` / `close` | `0x600aa8d0` / `0x600aa920` / `0x600aa894` |
| `operator new` / sized delete | `0x600aab64` / `0x601546d8` |
| `f_open` / `f_read` / `f_close` | `0x600be558` / `0x600be90c` / `0x600bef04` |
| `disk_read` entry / body | `0x600bbcd0` / `0x600bbc08` |
| Card transfer | `0x600c04c4` |
| Host transfer | `0x600bfa30`, `0x600c0f14`, start `0x600babb8` |
| Event wait | `0x600c0b94`, primitive `0x600b6764`, yield `0x600ad658` |
| Cache invalidate | `0x600b74c8` via `0xE000ED5C` |
| Log stub | `0x600aa68c` (`bx lr`) |
| Live `FIL` in the trace | `0x2004ced0` |
| Caller buffer | `0x2004a828` |
| `FIL` sector window | `0x2004cf20` (`FIL+0x50`) |
| Filesystem window | `0x200062c0` |

`FIL+0x10` held the file size. `FIL+0x38` held the bytes consumed. Close stores 0 at wrapper `+0x68`.

## Limitations

- Frozen image `74461dbe…` was not present.
- Stock `disk_read` was not completed by the emulator. The successful bytes came from the existing disk hook.
- The ISR that posts the transfer event was not disassembled.
- Unmount, card removal, project load, and import were not run against the open handle.
- Allocator headers were recorded and not interpreted as a proven chunk size.
- Executable size was not measured.
