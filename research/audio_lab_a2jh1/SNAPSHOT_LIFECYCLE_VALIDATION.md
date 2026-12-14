# Snapshot lifecycle

The published snapshot is the 64 velocity bytes plus phrase length, sensitivity percent, and tempo in tenths. Phase `GA_DONE` (2) is the only phase `genesis_audio_source_matches` accepts. The session does not store a PCM pointer, a sample-pool slot used as the source, or a file handle.

## Publish order

`genesis_audio_load` retires any previous snapshot first. It then opens `/AudioLab/source.gar` read-only (`FA_READ`, mode `0x01`), reads 80 bytes, reads one more byte, checks the record, and closes. Publication happens only when the 80-byte read returns 80, the extra read returns 0, the checker accepts the bytes, the close returns 1, and the record's length, percent, and tempo tenths equal the request. The velocities are copied after that close. The wrapper and the record are stack locals. They are not part of the session.

A failed load leaves phase `GA_CANCELLED` (6) because retire already ran, except a structural match that disagrees with the request, which sets `GA_ERR_CHANGED` (4). Neither phase is a valid snapshot. The velocity bytes are zero.

## What the emulator showed

Execution class for every load below is controlled native invocation. `disk_read` at `0x600bbcd0` was replaced in place with the emulator card fill. This is not stock USDHC completion and it is not hardware. The run is `evidence/emu_rows.json`, summarized in `NATIVE_TRANSFER_TRACE.tsv`. The call returned in about 1 emulated millisecond.

| Rule | Evidence |
|---|---|
| Publish a complete record | HJ1 and HJ17: phase 2, steps 64, sensitivity 55, tempo tenths 1200, the seven clean-fixture steps |
| Retire the previous analysis when a new load starts | HJ16: a valid phase-2 snapshot, then a bad-magic file, then phase 6 and an empty grid |
| A failed load does not leave a preview grid | HJ2 through HJ12: phase 6 and empty velocities |
| Same-visit regeneration keeps the grid | The loader does not set `GA_IDLE` after success. HJ15 loaded the same record again and published it. Root and clamp are applied later by `genesis_audio_event_word` without another file call |
| Length, sensitivity, or tempo mismatch | HJ19: return 4, phase 4, empty grid, for steps 16, tempo tenths 900, and sensitivity 15 against a 64 / 55 / 1200 file |
| Genesis exit | HJ20 called `genesis_audio_retire`. Phase became 6 and the velocity sum was 0. The widget-exit path in the linked UI calls the same retire and clears `prev.valid` and `dest_fp_hash` |
| Configuration change inside the widget | Length and sensitivity still call retire. The sample-slot parameter does not. Changing the slot must not reinterpret the record, and it also must not be required to match it |

`generate_audio` returns `GEN_AUDIO_STARTED` when begin does not reach `GA_DONE`, after setting the error state. That is the existing early return that stops `do_generate` from building a preview. The string is `No record` or `Record mismatch`. This UI function was linked and was not called from the emulator. The emulator called `genesis_audio_load` and `genesis_audio_event_word`.

## Not executed

Project transition was not run. Apply still compares `pattern_now` with the stored pattern id and still compares the destination hash. Those checks were not invoked. See HJ23 and HJ21 in the trace.

The completed snapshot does not depend on an open file. Close runs before the copy into the session. The snapshot does not depend on a native PCM pointer because the prototype never takes one.

Two comments in the patched `genesis_ui.c` still mention the sample slot and channel pointers. The function bodies do not. The bodies are the behavior that was linked.
