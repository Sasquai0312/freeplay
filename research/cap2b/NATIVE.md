# Native reader, memory, and timing notes

Evidence is from FreePlay 1.0.1 sources and `docs/FIRMWARE_NOTES.md` on commit `6f93f0fa4a29cd3d30a3b6b7265aff173a4bbf1e`. The unmodified production image was not re-linked in this environment: `CC=clang` clang 18.1.3 failed with `cave3` past `0x6003d928`. No firmware hook was added to observe a live voice.

## Reader lifecycle

Play+ sample tracks have one voice. The reader sits at instrument `+0xd8`.

| Field | Offset | Role |
|---|---|---|
| `RD_ACTIVE` | `+0x18` | sounding |
| `RD_DATA` | `+0x1c` | left-channel `s16 *` |
| `RD_REVERSE` | `+0x3d` | reverse |
| `RD_POS` | `+0x48` | current frame |

`docs/FIRMWARE_NOTES.md` records that a sample track has no note-off. A voice ends at its End, or when a new note starts on the same track. Stop does not end it.

Observed in FreePlay code, without claiming a new hardware trace:

- `stream.c` treats a changed `RD_DATA` as a new sample on that voice. Pointer identity is the binding key.
- While a streamed voice is active, `cfw_st_update` temporarily replaces `RD_DATA` with a window pointer and restores the original pointer after `fw_reader_update`.
- The stream pump skips a voice when `RD_ACTIVE` is clear. That skip is not a retirement acknowledgement.
- `slicer.c` audition sets `RD_ACTIVE` again only when `RD_DATA` still equals the sample's channel pointer. A retained pointer can become eligible for a new read without a new sample bind.
- `mod.c` peak metering reads 256 frames forward from `RD_DATA + RD_POS` while the voice is active. That is a UI read-ahead, and it runs only while `RD_ACTIVE` is set.
- Modulation writes live targets. Start, End, Attack, and Decay are read at note-on. A later modulation change does not by itself clear `RD_DATA`.
- Perform is a pad mode that holds effects. Nothing in the 1.0.1 sources shows Perform clearing a sample reader's source pointer.
- Pattern switch uses a queued pattern buffer (`PM_QUEUED`). A queued switch is a pending event. This qualification did not boot the emulator, so the exact frame on which a queued pattern rebinds a reader remains unmeasured.

Retirement cannot be inferred from Stop, from `RD_ACTIVE == 0`, or from a retained `RD_DATA`.

A scoped adapter can block new reads of a retired generation and wait until outstanding reads drain. The native reader has no generation field. Installing that adapter would be a production hook, which CAP2B does not authorize. Native integration of live buffer replacement stays BLOCKED.

## Guards

- Stock interpolation looks at neighboring frames. `stream.c` copies `a - 2` through `a + 2` for each output sample when the window is wide.
- UI peak reads 256 frames ahead of the current position.
- A RAM-resident capture buffer therefore needs at least 256 frames of guard on each side. The reconstructed engine uses 256.
- Streaming windows may span `88 * 128 + 4` frames. That window applies to streamed samples. A capture buffer must stay fully resident so the stock reader, not the stream window, is the playback path.

## Memory layout

`hooks.c` lowers `POOL_CAP` once per boot and writes an arena header at the new end. The header is `{used, ARENA_MAGIC, POOL_DATA, stream_bytes}`. Streaming state sits above the 64 KiB arena (`CFW_STREAM_RESERVE = 0x130000`). On Play+, a patch-heap header may sit at the pool end and point up to the arena.

`usbaudio.c` Sample-from-USB places a 65536-frame ring on the current pool tail.

A bare `POOL_CAP` decrement leaves the arena header at the old end. Discovery then fails. The isolated model admits a capture reservation only by lowering the pool end and writing a link header whose span reaches the unmoved arena. Arena size and stream reserve are unchanged. Loaded sample bytes are unchanged. Admission is refused when the USB ring is armed, because that ring also claims the pool tail.

This link header is a proposed contract. Current `hooks.c` already follows a patch-heap header, but it does not create a capture reservation.

## Timing

- The audio callback renders 128 frames, about 2.902 ms at 44.1 kHz.
- `BUF_PLAYHEAD` is a step index. It is not a within-block frame offset.
- `PROJ_TEMPO` is a float.
- If a bar edge is observed only as occurring inside some audio block, the sample error can be as large as 127 frames. That is block-level synchronization.
- The reconstructed rational clock counts millibpm. At 137 BPM a 4-bar pass is 309022 frames, while the truncated quotient is 309021.
- Over 64 bars, float32 beat accumulation matched the rational frame count at 120, 137, and 90.5 BPM, and differed by 1 frame at 128.25 BPM. Fractional tempo can drift. The rational clock is the capture reference.

CAP2A2 reported 365 missing source-frame requests on the wide streaming case. That observation is preserved. The streaming suite was not re-run here, because the production image did not link.
