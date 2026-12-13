# Playback coexistence

Stock firmware, emulator, audio callback enabled. This is not a hardware result and not a `GA_RUN` result. The edit lock was not taken. Interrupt masking was not changed.

`probe.wav` is 2048 frames of int16 mono. After import the channel pointer is `0x804d900c`. A CPU write hook on those 4096 bytes, plus a checksum, covered transport start, about 800 ms of running audio, a further 1500 ms, and the Play press that stops transport.

| Observation | Value |
|---|---|
| CPU stores in the span | 0 |
| SHA-256 after import, during play, and after stop | `23ab465ea251756cf54279da7002ad0f35e84cb8ff1531bb4211b48e20061445` |
| Same digest as the WAV payload after the 44-byte header | yes |
| Audio callback invocations by the end of the follow-up | 3535, including later UI time |
| Cursor | stayed `0x81ffee80` |

Stored copies of the pointer word `0x804d900c` in DTCM after stop:

| Address | Note |
|---|---|
| `0x200454e8` | The pool vector. `begin` of slot 0. |
| `0x2001b138` | Another stored copy. The instrument base was not resolved, so this is not labeled `RD_DATA`. |
| `0x200402cc` | Stored copy. The byte four bytes earlier is 0. |
| `0x200403d8` | Stored copy. The byte four bytes earlier is 16. |

`RD_ACTIVE` is reader+`0x18` and `RD_DATA` is reader+`0x1c`. A retained pointer is not an active read. The voice block at `0x60112eae` was not seen storing into this span. The callback was running, and the bytes did not change.

Audition was not run. Two pads were pressed in AV9 before the channel pointer was being parsed, so that run does not show two readers. The follow-up did not repeat the two-pad case.

Release tails were not separated from the stop press. Transport stop left the pointer stored in the pool vector, which is expected. It does not show that a voice released the buffer. The bump has no per-block free for a voice to call.
