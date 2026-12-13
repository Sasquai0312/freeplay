# Reset and persistent-state dependencies

Any design that trusts a session pointer, including a snapshot stored in that session, inherits these facts. They are not unique to live-bound analysis.

## Established

| Event | What happens to Audio Lab state |
|---|---|
| Cold boot | Stock startup clears `.bss`. The heap metadata is in `.bss`. The next boot does not see the previous session. |
| Detected warm reset or millis wrap | `cfw_ram_check` zeroes `cfw_ram` when `now < alive_ms` or the layout word mismatches. The heap objects stay allocated and become unreachable. A2H counted 6 objects and 7,728 bytes, including the Genesis UI and the 1,264-byte session. Later opens allocate new objects. No dangling CFW owner was found after the wrap, because the owners were cleared. |
| Early warm reset | If `alive_ms` from the previous run is already below the first check of the new run, the layout word can still match and `cfw_ram` is not cleared. Stale heap pointers can remain. A2I kept this as a residual memory-safety risk. No physical reset test was run. |
| Ordinary Genesis leave | The widget dies. The UI object and the session stay in `cfw_ram` and on the heap. A2J-A retires `GA_DONE` and clears the preview at the leave tick. |
| Long uptime | One leak of those objects per `fw_millis` wrap, about 49.7 days. A reboot recovers the bytes only in the sense that a cold boot rebuilds the heap. The wrap itself does not free them. |

`cfw_ram` sits in the gap the startup copy does not clear, so it is the persistence root across a warm reset. There is no second static root for the session.

## Earliest safe point

After a cold boot, or after `cfw_ram_check` has actually zeroed the block, the session pointer must be treated as empty until `genesis_audio_get` runs again. The magic check inside `genesis_audio_get` is only safe if the word it loads is still a CFW object or zero. It is not safe if the pointer names a previous boot’s heap. That is why the undetected early warm reset is still a blocker for trusting the object, snapshot or not.

No earlier point was established. Initialising a snapshot during `begin`, before `GA_DONE`, would publish a partial analysis. The phase gate is the earliest publication point, and it is not a reset-safety point.

## Prerequisite or not

Reset safety is a prerequisite for any claim that a session survives reboot. It is not a prerequisite for choosing whether a finished analysis must keep matching the live sample. A snapshot that dies with `cfw_ram` has the same reset exposure as today’s `vel[]`.
