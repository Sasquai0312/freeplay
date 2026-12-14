# File lifetime and content consistency

## Handle

`fw_file_open` puts a `0x250`-byte `FIL` on the DTCM heap and points the `0x70`-byte wrapper at it. The wrapper has to remain allocated for as long as the handle is used. A wrapper on the stack dies at the end of the function.

Two shapes fit the verified API:

1. Open, read one chunk, and close inside a single main-thread tick. The heap object is allocated and freed every tick.
2. Open once at the start of an acquisition, keep the wrapper in stable storage, read one chunk per tick, and close when the acquisition ends, is cancelled, or fails. One heap allocation for the whole interval.

Shape 2 matches "held for one cooperative acquisition interval." Shape 1 also works and does not need the handle to survive a tick, at the cost of a heap transaction on every tick. Neither shape was executed.

`f_read` advances the 64-bit position at `FIL+0x10`. A sequential reader does not need a seek if it keeps that object. Reopening each tick starts at the beginning unless the already-consumed bytes are discarded again.

## What a live handle does not mean

A live `FIL` does not freeze the bytes on the card. FatFs was not shown to snapshot the file at open. Another writer can replace the file, and a later read can observe the new bytes.

Observed writers, from S0C and the shipping callers:

- Project load installs samples from the opened project's sample folder and overwrites pool PCM.
- Import writes a workspace copy and then the pool.
- `export.c` writes a WAV through the same file API.
- `delproj.c` removes trees under `/Projects`.

The traced loader and importer do not open an unrelated directory. A source under a dedicated directory is outside those paths. That is not a lock. The user, or any other main-thread file call, can still replace or delete that file.

No filesystem lock was identified. Shipping callers run on the main thread and do not overlap a read with another file call in the traces we have. That is not proof they serialize. The contract is that acquisition runs on the main thread and does not overlap a project load, an import, or an export.

## Consistency requirement for a snapshot

A published snapshot may contain events from only one pass over one file. The pass records the data-chunk length at open. A short read before that length, a read error, or a change of path ends the pass and publishes nothing. Mixing the first half of one file with the second half of a replacement is a failed acquisition.

Card removal and a filesystem reset are not modeled by the emulator. `disk_status` in `hle.py` reports the card present for drive 2. A read error (`fw_file_read` returning -1) is the failure signal this map can name. It is not a detection of removal.
