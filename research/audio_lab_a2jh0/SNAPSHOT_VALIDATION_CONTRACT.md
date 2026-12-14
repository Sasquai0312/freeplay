# A2J-H0 snapshot validation contract

This is the minimum contract exercised by `a2jh0_check_rhythm` and `a2jh0_check_events`. It is not an adopted format. Every external byte is untrusted. The FNV-1a word detects an accidental change in the bytes it covers. It is not an authentication of the sender, and a correct checksum does not excuse a failed structural check.

Destination identity, the recovery flag, native pointers, and allocator state are not fields in either record. The device establishes those locally.

## Rhythm record, 80 bytes

| Offset | Size | Rule |
|---|---:|---|
| 0 | 4 | Magic `0x31524147` (`GAR1` little-endian) |
| 4 | 2 | Version must be 1. Any other version is rejected. |
| 6 | 2 | Phrase length 1 through 64 |
| 8 | 1 | Sensitivity 0 through 100 |
| 9 | 1 | Flags must be 0 |
| 10 | 2 | Tempo in tenths of a BPM, 200 through 4000 (20.0 through 400.0) |
| 12 | 64 | Velocities. Zero is a rest. Any byte is structurally legal. |
| 76 | 4 | FNV-1a of the first 76 bytes, offset basis 2166136261, prime 16777619 |

The loader asks for 80 bytes and then one more byte. The first read must return 80. The second must return 0, which this model treats as end of file. A short read is rejected. A file with one extra byte is rejected. A file whose length cannot be observed because `fw_file_read` reports end of file as −1 rather than 0 would be rejected by this model. That return convention was not re-proven in this phase.

## Event record

| Offset | Size | Rule |
|---|---:|---|
| 0 | 4 | Magic `0x31454147` (`GAE1`) |
| 4 | 2 | Version 1 |
| 6 | 2 | Event count 0 through 64 |
| 8 | 2 | Phrase length 1 through 64 |
| 10 | 2 | Tempo in tenths, 200 through 4000 |
| 12 | 1 | Sensitivity 0 through 100 |
| 13 | 1 | Flags must be 0 |
| 14 | 2 | Must be 0 |
| 16 | 8 each | Tick as `u32`, note 0 through 127, velocity 1 through 127, duration 1 through 960. Ticks must strictly increase. |
| end | 4 | FNV-1a of every preceding byte |

The total length must equal `16 + count * 8 + 4` and must not exceed 532. The loader reads a 20-byte prefix, rejects a count above 64 before reading the rest, then reads exactly the declared tail and one extra byte that must return 0.

An event record that passes these checks is still not the input `generate_audio` consumes. The preview path consumes the step grid. Off-grid ticks are structurally allowed inside the duration and order rules, and they are not converted into `vel[]` by this model.

## What the device must still decide locally

A valid record does not select a destination, clear a recovery lock, or name a native address. Apply continues to use the destination hash, the pattern id, and the recovery flag that the device already computes. A record that arrives during a project change is stale for the same reason a finished analysis is stale: the device, not the file, decides that the binding still holds.
