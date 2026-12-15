# A2J-H3 DMA memory-region assessment

## Observed destinations (H3-01, emulator `disk_read` args)

| Layer | Address (example) | Region | Role |
|---|---|---|---|
| Logical `fw_file_read` 80 B | `0x2005f43c` | DTCM/SRAM stack | `rec[80]` in `a2jh1_read_rhythm` |
| Logical `fw_file_read` 1 B | `0x2005f43b` | DTCM/SRAM stack | `extra` (unaligned) |
| `disk_read` buffer (metadata) | `0x200062c0` | DTCM/SRAM static | Filesystem shared sector window (F0A) |
| `disk_read` buffer (file data) | `0x2004e358` | DTCM/SRAM heap | `FIL+0x50` sector window (`FIL` `@ 0x2004e308`) |

An 80-byte application read does **not** produce an 80-byte controller transfer. FatFs issues sector-sized (`count=1` → 512 B) reads into an internal buffer, then CPU-copies the requested bytes to the stack destination.

## Region suitability (static / device evidence)

| Buffer | Ownership | Alignment | Cache | Controller accessibility | Lifetime |
|---|---|---|---|---|---|
| Stack `rec` / `extra` | Call frame of `a2jh1_read_rhythm` | 80 B slot 4-aligned; 1 B slot not | Normal DTCM/SRAM | **Not observed** as `disk_read` destination | Ends when read function returns (after close) |
| FIL object (592 B) | `operator new` / close delete | Heap | DTCM/SRAM | FIL body not a transfer target; window at `+0x50` is | Freed on returning close |
| FIL sector window | Inside FIL | 4-aligned in H3-01 | Same as FIL | **Observed** as `disk_read` destination (emulator hook fill) | Lives until FIL free |
| FS window `0x200062c0` | Native FatFs/static | 4-aligned | DTCM/SRAM | **Observed** for directory/metadata sectors | Process-global / FS object lifetime |
| Card bounce `(card+0x38)` aligned+`0x20` | Card object `0x20006d28` | 32 B | Conditional clean/invalidate on host `+0x84` | Static path only (not entered under emulator) | Card object lifetime |

## Limitations

- Emulator `disk_read` hook **fills** the destination with `mem_write`; that is **not** physical DMA.
- Whether the USDHC DMA engine can reach DTCM/SRAM addresses used above was **not** proven offline. Preserve as uncertainty.
- Direct vs bounce selection at `0x600c04c4` was not executed; only static F0A rules + observed argument alignment apply.
- SDRAM was not used as a destination in these GAR1 traces.
