# Native source revision audit

The question is whether Play+ 1.3.0 already keeps a reliable revision of the audio source. Each row is an investigation target. None of them was assumed to exist.

The pool entry layout used by `cfw_pool_sample` is in `cfw/targets/playplus-1.3.0/target.h`, marked verified with the slice feature. One live entry was read from the imported `a2h_multi` slot during this phase (88,200 frames, one channel). Its 0x38 bytes are in `results/si/summary.json` under `pool_entry`.

| Offset | Documented meaning | Live `a2h_multi` word |
|---|---|---|
| `0x00` | `std::vector<s16*>` begin | `0x2004abe0` |
| `0x04` | vector end | `0x2004abe4` (one pointer) |
| `0x08` | not named by CFW | `0x2004abe4`, equal to end |
| `0x0c` | frame count | 88200 |
| `0x10` | rate, float | present |
| `0x14` | name, then zeros through `0x37` | `a2h_multi` |

`0x08` matches the third word of a one-element `std::vector` whose capacity equals its size. It was not treated as a generation counter. The name tail is zeros on this entry. A zero is not a revision id.

## Candidates

| Candidate | Provenance | What it does | Same-slot replacement | In-place PCM | Project change | Reuse / rollover | Adopted |
|---|---|---|---|---|---|---|---|
| Sample modification counter | No field in the verified entry. No symbol. | Not found | No | No | No | n/a | No |
| Sample generation id | Same. The session magic `GA_MAGIC` is an Audio Lab object tag, not a sample generation. | Not a source id | No | No | No | The session magic is constant `0x47414131` | No |
| Pool mutation counter | Pool object is `project+0x418`. CFW reads entries and folder meta (`POOL_META`). No mutation counter is documented or read. | Not found | No | No | No | n/a | No |
| Project generation id | `PROJ_NAME` at `project+0x2c` is the open project name (`FUN_600cd1d4`). `PROJ_DIR` at `+0xe4` is the folder. Neither is a generation counter. | Name can be copied over. Two projects can share a display name. | No | No | Only if a load rewrites the name, which was not observed | Name reuse is possible | No |
| Dirty-state flags | `CTRL_DIRTY_A` / `CTRL_DIRTY_B` are set with `fw_undo_push` for sequencer edits (`target.h`, G1 undo notes). | Marks the pattern dirty | No | No | No | Flags clear through the stock save path; they do not name a sample | No |
| Sample replacement notification | `fw_import_files(project, dir, names, count, folder)` loads files into the pool. Return codes are 0, 1 no memory, 2 full. No callback into Genesis. | Load, not a revision event | A new entry usually gets new pointers or a new frame count. A same-tuple reload is the ABA case and is not signaled. | No | No | Import can reuse a slot index | No |
| Destructive edit notification | No CFW symbol writes PCM in place. Start/End edits step parameters 10 and 11, not the pool bytes. | Playback window on a step | No | No | No | n/a | No |
| Undo / redo notification | `fw_undo_push` at `0x600ecfb9`, `ctrl+0x23a8`. Groups sequencer `setParam` calls. Redo is an unverified soft-key string (G1). | Pattern undo | No | No | No | One snapshot until the next push | No |
| Sample object lifecycle | The entry is a pool slot. `cfw_sample_get` fails when frames are 0 or the channel vector is empty. There is no generation event. | Presence check | Slot index can be reused after delete | No | The pool pointer hangs off the project object | Slot 0..254 are stable indices | No |
| Project load / unload event | No CFW hook. `Menu > File > Delete Project` deletes a folder under `/Projects` and does not touch `/workspace` (`delproj.c`). | Delete of a saved copy | No | No | The open project stays | n/a | No |

## Safe access

`cfw_sample_get` / `cfw_pool_sample` re-reads the entry and returns 0 when the slot is empty. `genesis_audio_source_matches` then compares channel pointers, channel count, and frames with the values stored at `begin`. That read is the verified access. It does not hash PCM, and it does not require a generation counter.

No undocumented word was promoted to a revision id from the one live entry.

## Conclusion

The verified firmware surface has no sample revision, no pool mutation counter, and no project generation id that distinguishes in-place PCM, a same-tuple replacement, or a project reload. The strongest checked identity remains the pool tuple plus the Audio Lab slot, length, sensitivity, and tempo formula from A2J-A.
