# A2J-H3 successful transfer contract

## Static contract (stock `disk_read`, A2J-F0A; addresses reverified)

On every disassembled success path:

1. Transfer start at `0x600babb8` returns 0.
2. Event at `host+0x6c` is cleared.
3. Wait at `0x600c0b94` returns success (not timeout `0x37de`).
4. Optional second wait for data bit when a data descriptor is present.
5. If host `+0x84` is 1, cache invalidate (`0x600b74c8`) over the destination range completes (`dsb` + `DCIMVAC`).
6. Bounce `memcpy` (if bounce path) completes.
7. Status check `0x600bf98c(card, 0x258)` returns `0x734`.
8. Host lock released; `disk_read` returns 0 to FatFs.

No success path returns while `0x600c0f14` is still waiting. The wait may yield, but the caller of `disk_read` does not continue until the wait ends.

## What success implies / does not imply

| Claim | Status |
|---|---|
| Command/data wait returned success in static model | Supported (static) |
| Optional cache invalidate finished before return | Supported when `+0x84` set |
| Bounce copy finished before return | Supported on bounce path |
| Event producer identified | **Not established** |
| All DMA destination writes finished (physical) | **Not established** |
| Emulator successful read ≡ physical DMA validation | **Forbidden / false** |

## Application-level success (GAR1, this phase)

`a2jh1_read_rhythm` returns 1 only after:

- Open succeeds (592 B FIL allocated),
- Read 80 returns 80,
- Read 1 returns 0 (EOF),
- Close returns 1 (FIL freed on returning close paths),
- `a2jh1_check_rhythm` accepts the record.

`genesis_audio_load` publishes only after identity match. H3-01 emulator UI path: phase `DONE`, preview valid.

Static destination lifetime for the **logical** stack buffers is bounded by the synchronous call that finishes close before return. Physical controller completion remains a retained blocker, not a newly established failure of that software order.
