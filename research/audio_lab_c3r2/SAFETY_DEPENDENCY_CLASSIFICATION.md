# C3-R2 safety dependency classification

Retirement is limited to checks that the proposed file-based architecture makes redundant. Destination, project, reset, cancellation, and recovery requirements stay in every candidate. Snapshot approval does not relax those checks.

The measurement images are fail-closed. `c3r2_closed()` is a stack local whose value is zero, and every retired entry point returns `GA_ERR_READ` before it touches PCM, a native file, a preview, or Apply. The bytes after that guard are what the link measures. The images were shredded and were not executed.

## What each candidate may retire

| Candidate | Retired check | What that check protected | Why the proposed architecture can drop it | What stays |
|---|---|---|---|---|
| R2 | Loads and stores of `ch0` and `ch1` | Native PCM lifetime for the duration of the step loop | A file reader does not hold native channel pointers. The pool lookup still runs so the rate and frame count stay available. | `same_source`, both `source_matches` calls, destination hash, recovery, cancel, heap precheck, rhythm engine |
| R3 | `same_source` and both `source_matches` call sites | Original live-bound source identity (the pointer pair captured at begin) | A file path does not have those channel pointers. The symbol stays, reduced to the session-magic test, because `gc_keep` retains it. | Slot, length, sensitivity, tempo bounds, and the pool-rate re-read inside `audio_binding_ok`. Destination hash. Recovery. Cancel. |
| R4 | R2 and R3 together | PCM pointers and pointer identity | Both are specific to native channel acquisition. | Everything listed as staying under R2 and R3 |
| R5, R6, R7, R7b | R4, plus the `cfw_sample_get` call inside `begin` | Pool tuple as the acquisition source | The reader model takes rate and channel count from the WAV header. | The pool-rate re-read inside `audio_binding_ok` stays, so this measurement does not also delete analysis-configuration checks. |

## Checks that stay because they protect something else

| Protection | Where it lives | Measurement treatment |
|---|---|---|
| Native PCM lifetime | `ch0` and `ch1` | Retired only in R2 and later, and only inside the measurement body. Production `genesis_audio.c` is unchanged. |
| Live-bound source identity | `same_source`, `source_matches` | Retired only in R3 and later. |
| Completed snapshot validity | `GA_DONE`, `audio_retire_done`, clearing `prev.valid` and `dest_fp_hash` when the widget closes | Kept. |
| Analysis configuration | `audio_binding_ok` checks of slot, length, sensitivity, tempo, and `rate * 15 / bpm` | Kept, including the pool re-read. |
| Destination pattern validity | `hash_dest`, `dest_fp_hash`, pattern id, track length | Kept. `do_apply` on R3 is 20 bytes smaller because the pointer check left. The hash check remains. |
| Project lifecycle | `audio_retire_done` on project and density changes | Kept. |
| Cancellation | `genesis_audio_cancel`, Back during `ST_RUN` | Kept. Reader models also contain a close call, which the fail-closed guard does not reach. |
| Recovery locking | recovery flag checked before Apply | Kept. |
| Persistent session validity | magic, `genesis_audio_get`, malloc failure | Kept. Reader models request 1,368 bytes instead of 1,256. |
| Memory safety | `genesis_heap_fits`, no new extension BSS, wrapper placed after `buf` in the session object | Kept. The linker rejected an extension BSS wrapper. The 112-byte wrapper is a field of the heap session. |

## What was not treated as removable

`genesis_audio_begin`, `genesis_audio_step`, `genesis_audio_get`, `genesis_audio_cancel`, and `generate_audio` each contain acquisition logic and also contain shared work. The measurement bodies keep the shared work: tempo and step bounds, `alr_init`, `alr_process`, onset folding, the cancel phase store, and the session allocator. Removing a whole function because it contains a PCM load would delete the rhythm engine and report a recovery the product cannot use.

`audio_binding_ok` still re-reads the pool rate. That re-read is the wrong check for a file-rate design, and it is also analysis configuration. Leaving it in keeps the measured recovery from including a safety cut this phase did not justify.
