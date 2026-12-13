# Instrumentation coverage

The watches sit in the research scripts. They do not patch the image.

| Watch | What it sees |
|---|---|
| `UC_HOOK_MEM_WRITE` on a range | CPU stores whose address falls in the range, including stores the audio callback performs. The callback is entered by `hle.enable_audio` as a host `call_fn`, so `ipsr` stays 0. The script tags that window `audio-callback-cpu`. |
| `ipsr` on the emulator object | SysTick and other `call_isr` entries. Allocations in this run were `ipsr` 0. |
| Wrapped `mu.mem_write` | Host writes. The SD model uses this for `disk_read`. A CPU hook does not see those writes. |
| `hook_addr` on `0x600ab610` and `0x600ab63c` | Entries to the bump allocate and the reset, including `blx` through the vtable. |

Unmodeled: sample-buffer DMA. The emulator has no eDMA copy into SDRAM. LED DMA is a host flag write. Audio output is rendered by the CPU callback and then dropped. A quiet CPU watch is not a claim about a device DMA engine.

## Coverage tests

Run on a scratch arena at `0x2007F040` before boot. The real arena was not the target.

| Test | Result |
|---|---|
| Host `mem_write` of 4 bytes at `0x2007F000` | Host log recorded it. CPU hook count stayed 0. |
| CPU `str r1, [r0]` at `0x2007E000` | CPU hook recorded `0xA5A5A5A5` at `0x2007F010`, PC `0x2007E000`. |
| `bx lr` with no store | CPU hook count did not rise. |
| `call_fn` of `0x600ab610` with size 8 | Entry hook fired. Return `0x2007F080`. Cursor became `0x2007F088`. Remaining became 56 (`0x40 - 8`). |
| `call_fn` of `0x600ab63c` | Entry hook fired. Cursor became `0x80000000`. Remaining became `0x02000000`. |

The CPU watch can see a real store. A silent CPU watch does not mean the host SD path was silent. Import below shows both.
