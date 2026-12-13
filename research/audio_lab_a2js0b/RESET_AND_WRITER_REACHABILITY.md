# Reset and writer reachability

## Reset

| Path | Evidence | Can it run during acquisition? |
|---|---|---|
| Direct `bl` `0x600ad756` to `0x600ab63c` | Static scan: one edge. Dynamic: the reset ran once, at boot 32 ms. | Boot only, in this trace. An indirect caller is not excluded by the static scan. None fired after boot in the scenarios that ran. |
| Cursor store `0x600ab642` | The reset's own `strd`. | Same event. |
| Cursor store `0x600ab620` | The bump advance. 58 times at boot, none after. | A later alloc would advance the cursor. It would not rewind it. None ran after boot. |
| Cursor store `0x60030392` | Startup zero, value 0, before the reset. | Not observed again. |
| Literal address of the cursor | Absent. The only literals are the vtable slot `0x60076be8` holding `0x600ab611`, and `0x600ad624` holding the vtable pointer. | Callers use the object pointer. |

Classification of the boot reset: verified execution ordering for the scenarios after the snapshot. It is not a verified exclusion of every future indirect call. Project load was not completed, so it is not covered.

## Writers of the selected span

The span is `[0x804d900c, 0x804d900c + 4096)`.

| Writer | Context | Classification |
|---|---|---|
| Byte copy at `0x60150a52` (`ldrb` / `strb` loop from `0x60150a40`) | Thread, during import. 512 stores. | Observed during import. Not observed during playback. |
| Host `disk_read` via `mu.mem_write` | Host, during import. Seven 512-byte writes from `0x804d91e0` through `0x804d9de0`, 3584 bytes. | Observed during import. The CPU hook does not see it. |
| Audio callback and the voice block `0x60112eae` | Audio callback enabled for playback. | No CPU store in the span. Checksum unchanged, so no modeled writer changed those bytes. |
| Menu import while `ST_RUN` | Not run. The session image is absent. | Unresolved for Audio Lab. A2G's panel exclusion is historical and was not re-run. |
| Delete Unused | The command ran. The span checksum was not retaken in that row. The cursor did not move and slot 0 stayed. | The command did not release the bump block. |
| Project load | The browser opened. The load did not run. | Unresolved. |
| Sample edit | No gesture. | Unresolved. |

Import is a real writer of the span. It runs on the main thread and through the host SD path. Playback of this span, with the audio callback running, did not change it.
