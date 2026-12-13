# PCM ownership and lifetime

Two memories are involved, and they are not the same allocator.

The Audio Lab session lives in the DTCM nano-malloc arena `[0x2003b264, 0x2005ca64)`. The sample frames live in SDRAM. A2E read them at `0x80xxxxxx` after the stock importer ran. Audio Lab’s one `_malloc_r` does not create those frames, and freeing or locking the DTCM heap would not, by itself, define who owns the frames.

## What Audio Lab actually holds

`genesis_audio_begin` calls `cfw_sample_get`, which reads the current project’s pool entry and copies `ch[0]`, `ch[1]`, channel count, and frame count into the session (`genesis_audio.c`). Those are pointer values. The function does not copy the frames.

`genesis_audio_step` is the only Audio Lab function that loads PCM samples:

- It runs only while `phase == GA_RUN`.
- Before each chunk it calls `same_source`, which re-reads the pool entry and compares pointer values, channel count, and frame count. It does not compare bytes.
- Mono then reads `a->ch0[a->pos + i]` straight into `alr_process`.
- Stereo copies one chunk into `a->buf[]` and passes that copy.
- `alr_state` keeps hop energy, frame counts, and onset fields. The header says it has no PCM window. `alr_process` does not store the input pointer (`al_rhythm_min.c`).

`genesis_audio_cancel` changes `GA_RUN` to `GA_CANCELLED` and leaves `ch0` and `ch1` in place. The next `genesis_audio_step` returns immediately because the phase is not `GA_RUN`, so those stored addresses are not loaded. `same_source` compares them as values and does not load the samples either.

After `GA_DONE`, Generate reads `vel[]` and builds preview events. A2J-A’s `audio_binding_ok` re-reads the pool entry (tuple, slot, length, sensitivity, tempo formula) before that consume. Apply’s `genesis_audio_source_matches` re-reads the tuple. Neither path loads PCM samples. The demonstrated stale Apply is a byte change under a tuple that still matches.

## Ownership that is established

| Object | Owner, as far as the records go |
|---|---|
| Pool entry, 0x38 bytes | The sample pool at `project + 0x418`. `cfw_pool_sample` reads `pool + 0x04` and indexes by slot. |
| Channel-pointer vector | The three words at the start of the entry. A2J-A2’s live `a2h_multi` entry had begin `0x2004abe0`, end `0x2004abe4`, and the third word equal to end. That third word was not adopted as a generation. |
| SDRAM frames | Created by the stock importer (`fw_import_files` at `0x600ccea1` in the A2J-A2 audit). A2E counted 369 `operator new` calls while importing six WAVs. Which of those calls allocated the SDRAM frames, and whether a second allocator is involved, was not separated. |
| Session `ch0` / `ch1` | Copies inside an object owned by `genesis_ui`, which is owned by `cfw_ram.pages`. Audio Lab retains the copies until the next `begin` overwrites them. It does not own the frames. |
| `vel[]` and preview events | Derived values in CFW objects. They do not contain a sample pointer. |

## Ownership that is unknown

- Who is allowed to write the SDRAM frames after import. No CFW function that stores into the channel buffer was found. Start/End writes step parameters 10 and 11, not the frames. The sample instrument vtable `fw_inst_vt_sample` (`0x600892e4`) and the audio render hook `0x600ad379` exist. Their relationship to these frames was not traced.
- Who frees the SDRAM frames. Delete Unused removes the pool entry (A2J-A2: the slot left the pool). The free call itself was not observed. The old pointer was not reused in that one re-import. That does not prove the old buffer was released or that it stayed mapped.
- Whether a sample voice holds its own copy of the same address, and whether that copy can outlive the pool entry.
- Whether a project load frees the pool object while `cfw_sample_get` can still be called. That load was not executed.

Pointer values alone are not ownership. `0x80ac2f7c` in the ABA log is the address the pool held before delete. It is not evidence that Audio Lab, the voice, or the importer still had a live reference after the entry disappeared.

## Lifetime the current code requires

From `begin` through the last chunk read inside a `GA_RUN`, the pool entry and the frames it names must stay mapped. The analysis is cooperative: a long sample spans many main-loop ticks, up to 1,024 frames per tick. `same_source` between chunks sees a replaced entry. It does not see a byte edit, and it does not see a free that happens after the check and before the load.

After `GA_DONE`, the current contract still requires the pool entry to be readable at Generate and at Apply. It does not require the frames to stay unchanged, and the code will not notice if they change. That is the demonstrated failure.

After cancellation, Audio Lab has no executable load of those frames. A stock voice could still load them through its own pointer. That path is hypothetical until it is traced.

## Demonstrated versus hypothetical

| Pathway | Class |
|---|---|
| Synthetic in-place PCM after `GA_DONE` is consumed and Applied | Demonstrated on the emulator |
| Frame-count change is rejected by the tuple check | Demonstrated |
| Delete Unused plus re-import changes the pointer and the analysis follows the new frames | Demonstrated. Not an ABA of the old tuple |
| A native editor writes the frames during a chunk, after `same_source` | Hypothetical. No such editor was found |
| A voice keeps the SDRAM address after the pool entry is gone | Hypothetical |
| A project load frees the pool and a later `cfw_sample_get` follows a stale project pointer | Hypothetical. The load was not run |
