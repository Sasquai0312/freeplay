# Next phase

## Decision

`A2JF0A_NATIVE_STREAMING_IO_OFFLINE_SUPPORTED`

One stock file wrapper, opened once, returned the fixture in order across real emulator ticks. The same buffer was safe to reuse after each successful return. EOF is a short read and then 0. A missing file frees the 592-byte `FIL`. An injected read error returns -1 and leaves the free to close. The stock `disk_read` success paths return only after their event wait. That is an offline contract, not a hardware one.

## Next action

Controlled executable capacity recovery.

The reader this contract describes does not have a measured `.text` size, and the feature margin is 204 bytes. The recovery phase should make room for one documented path, the PCM16 header walk, and reads of at most 1,024 bytes into the existing session buffer, plus the `0x70` wrapper living somewhere that is not a preview or destination field. It should not lower the 2,048-byte reserve and should not spend the 592-byte heap request as if it were executable room.

## Why this action

The offline interface is concrete enough to size that work: F-C, `fw_file_open` / `fw_file_read` / `fw_file_close`, no seek, no importer, no new browser. Another filesystem investigation is not the missing piece. Owner review of an implementation would skip the capacity fact. Returning to pointer acquisition does not use the contract this phase just measured. Stopping would drop a target that is already written in `RESOURCE_RECOVERY_TARGET.md`.

## Still required before hardware or a reader

- The capacity phase, separately authorized.
- Physical `disk_read` completion, including the event ISR and any DMA write after it. Not this emulator.
- Card removal and a writer touching the source file. Still unresolved. A live handle is not immutable content.
- The existing destination-staleness and session-allocation blockers. This design does not clear them.

No token here authorizes implementation, a link, a PPF, hardware, or P2.
