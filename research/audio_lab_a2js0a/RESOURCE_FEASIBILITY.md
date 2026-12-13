# Resource feasibility

Historical measured values, unchanged this phase: extension 63,284 bytes, margin 204, reserve 2,048, session 1,256, allocator chunk 1,264. The reserve stays 2,048. Nothing was linked. Estimates below are not measurements.

| Strategy | Extra code | Extra persistent RAM | Temporary RAM | Dynamic allocation | Execution cost | Synchronization | Reverse engineering left |
|---|---|---|---|---|---|---|---|
| A, bump lifetime, after validation | A cursor check is a few loads of `0x20004d14` and `0x20004d18`. Uncompiled. Likely inside the margin if it is only that. Not measured | None if the check uses registers | None | None | Two loads per chunk or per tick | None | The write-watch and the project-load cursor trace |
| B, current ordering | Zero. It is the current program | Zero | The existing 1,024-byte stereo buffer | None beyond the existing session | The existing chunk loop | None | Does not close content or project load |
| C, voice-inactive gate | A walk of the sample-track readers. Uncompiled | None | None | None | A few pointer compares before `begin` | None | The note-on store and audition voices |
| D, edit lock across ticks | The lock calls already exist | None | None | None | Audio interrupt 0 stays masked for the analysis | Unacceptable for playback. Does not lock the main thread | Not recommended |
| E, file streaming | A reader and file state. Uncompiled. Not assumed to fit in 204 bytes | A handle and an offset, or reuse of the session buffer | At least one chunk | Prefer the existing buffer. A new allocation would need the 1,264-byte chunk and the 2,048-byte reserve stays untouched | SD reads per chunk, unmeasured | The card lock, unmeasured | A real WAV parser address, which this phase did not establish |

No strategy here recovers capacity. No strategy reduces the reserve. A check that does not fit in 204 bytes waits for a later capacity phase, which is not the next action.
