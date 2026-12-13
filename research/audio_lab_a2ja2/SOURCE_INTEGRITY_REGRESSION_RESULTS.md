# Source integrity regression results

Candidate container `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c`. This is the reconstructed A2J-A image. No A2J-A2 bytes were linked, so baseline behavior and candidate behavior are the same measurement on that file. Frozen C2-A differs only on the leave of a finished-but-unconsumed analysis, which A2J-A already changed.

Every row is an emulator result. Synthetic pool writes are harness RAM stores. They are not stock sample-editor gestures.

`prev.valid` at harness offset 139 reads 0 on this image even when a preview is on screen. Acceptance uses `st`, `n_ev`, phase, toasts, and whether Apply wrote.

## SI scenarios

| Id | Execution | What happened | Expected under the written contract | Actual | Status |
|---|---|---|---|---|---|
| SI1 | Synthetic frame count at entry `+0x0c` while phase was `GA_DONE` | Held phase `DONE`. Next Generate reached `PREV` with 4 events and did start a new analysis (`consumed_without_analyzing` false). | A frame-count change fails the tuple, so Generate must not consume `vel[]`. | It did not consume the held analysis. | PASS |
| SI2 | Synthetic XOR of one PCM word while phase was `GA_DONE` | Held phase `DONE`. Next Generate reached `PREV` with 4 events and consumed the held analysis (`consumed_without_analyzing` true). | PCM bytes are outside the tuple. The current contract consumes the analysis. | Consumed. The bytes were not part of the check. | Demonstrated defect. Not a pass of content protection. |
| SI3 | Authentic preview, then synthetic PCM XOR, then Apply | Analysis `PREV`, 4 events. Apply wrote. No “Stale preview”. | Apply’s source check is the tuple. A PCM edit under a stable tuple is not rejected. | Wrote. | Demonstrated defect. Not a pass of content protection. |
| SI4 | Synthetic same-tuple PCM change, then Apply | Tuple `(channel, 1, 88200)` unchanged. The word changed. Phase before Apply `IDLE`. Apply wrote. No “Stale preview”. | Same as SI3. This is the ABA shape produced by a harness write, not by Delete Unused. | Wrote. | Demonstrated defect. Authentic ABA remains the Apply `identity_aba` case, reported with that suite. |
| SI5 | Unsupported | No project-load call is wired. Delete Project does not touch `/workspace`. | A project replacement with the same indices cannot be executed here. | Not executed. | BLOCKED |
| SI6 | Synthetic rate-float poke | Consume path while `GA_DONE` was held: new analysis (`consumed_without_analyzing` false), then `PREV`. Fresh preview, then the same poke, then Apply: wrote, no “Stale preview”. | The tempo formula is on the consume path. Apply’s `source_matches` does not read rate. | Split result, matching that contract. No verified native rate editor was used. | PARTIAL. Consume path holds. Apply does not see rate. |
| SI7 | Unsupported | `fw_undo_push` records sequencer edits. No PCM undo or redo was executed. | A content undo cannot be shown. | Not executed. | BLOCKED |
| SI8 | Authentic encoder, then a second case with synthetic PCM | Encoder move to another slot: Apply wrote nothing, toast “Generate first”, `n_ev` 0, `st` `CFG`. PCM XOR after a preview: Apply wrote, no “Stale preview”. | Slot change drops the preview. PCM under a stable tuple does not. | Both halves match that split. | Encoder half PASS. PCM half is the same demonstrated defect as SI3. |
| SI9 | Authentic 15 ms Click, then leave, then reopen Generate | Sample immediately after the click was already `PREV` / `IDLE`. `saw_run` false. Leave: 0 extension allocs, 10 stock mallocs. Reopen Generate reached `PREV` with 4 events. | Record whether `GA_RUN` was visible. A finished analysis may leave as `IDLE`. | `GA_RUN` was not visible. Reentry still analyzed. | Observed. This is not the in-flight exit. SI10 is. |
| SI10 | Authentic Back only after a read of `GA_RUN` | See `ACTIVE_ANALYSIS_EXIT_TRACE.md`. `saw_run` true. Back stored `CANCELLED` while `wmode` stayed 7. Leave kept `CANCELLED`, 0 extension allocs, 10 mallocs, `sbrk` unchanged. Next Generate reached `PREV` with 4 events. | An in-flight analysis must not be consumed as a finished result. | It was cancelled, then a new Generate ran. | PASS for the session stepper. Not proof a stock voice dropped the PCM. |
| SI11 | Synthetic hold of `GA_DONE`, then authentic Generate, no poke | Held phase `DONE`. Generate reached `PREV` with 4 events and consumed it (`consumed_without_analyzing` true). | Same-visit reuse of a still-bound finished analysis is allowed. | Consumed. | PASS. Positive reuse control. |
| SI12 | Authentic analysis then Apply, no poke | `PREV`, 4 events, Apply wrote 1 entry, 0 extension allocs during Apply, no “Stale preview”. | A fresh unchanged-source preview may Apply. | It applied. | PASS. Positive Apply control. |

## Repeated SL scenarios

Re-run on this container with `a2ja_lifecycle.py`. Exit 0. Elapsed 768.2 s. Traces in `results/sl/`.

| Id | Execution | Actual on this image | Status |
|---|---|---|---|
| SL1 | Authentic leave after a consumed preview, then Generate | Same UI and session. Leave phase `IDLE`, 0 extension allocs, 10 mallocs, `sbrk` `0x2005ca4c` both sides. Reopen Generate reached `PREV` and did start analysis (`consumed_without_new_run` false). Event count matched. | PASS |
| SL2 | Leave, then a synthetic frame-count change, then Generate | Leave happens before the poke, so the next Generate is a new visit. It reached `PREV` with 4 events, matching the first count. | PASS as a legitimate Generate after leave. The held-analysis frame check is SI1. |
| SL3 | Authentic encoder source change, then Generate | First preview 4 events. After the slot change, `n_ev` 0 and `st` `CFG`. Second analysis 7 events. | PASS |
| SL4 | Synthetic in-place PCM, then Apply | Apply wrote. No “Stale preview”. | Same demonstrated defect as SI3. Frozen C2-A also wrote. |
| SL5 | Unsupported project load | Not executed. | BLOCKED |
| SL6 | Click, sample, leave | Sample was `phase=RUN`, `st=RUN`. Leave phase `CANCELLED`, 0 extension allocs, 10 mallocs. Reopen Generate `PREV`, 4 events, phase then `IDLE`. | PASS for the leave tick. See the exit trace. |
| SL7 | Leave after a preview, reopen, Apply | Apply toast “Generate first”. | PASS. The preview did not survive the leave. |
| SL8 | Authentic encoder, then Apply | Wrote nothing. Toast “Generate first”. | PASS |
| SL9 | Pad toggle, then Apply | Wrote nothing. `stale` true. | PASS |
| SL10 | Three analyze / leave / reopen cycles | `same_ui` true. UI `0x2004d738` and session `0x2004e3d0` on every visit. Each visit reached `PREV` with 4 events. Each leave cleared `n_ev` to 0. | PASS |
| SL11 | Empty slot, then a real sample | Empty slot `st=ERR`, phase `ERR_READ`. Retry `PREV`, 4 events. | PASS |
| SL12 | 15 ms Click, then leave | The sample was already `PREV` / `IDLE` with `n_ev` 4. Leave phase `IDLE`, 0 extension allocs, 10 mallocs, `n_ev` 0. Reopen Generate `PREV`. | Observed. Does not show exit during `GA_RUN`. |
| SL_UNCONSUMED | Synthetic hold of `GA_DONE`, then Generate in the same visit | Held phase `DONE`. Consumed without a new analysis. `PREV`, 4 events. | PASS. Allowed same-visit reuse. |
| SL_LEAVE_DONE | Synthetic hold of `GA_DONE`, then leave, then Generate | Leave phase `CANCELLED`, 0 extension allocs, 10 mallocs. Reopen still `CANCELLED`. Next Generate did analyze (`consumed_without_analyzing` false) and reached `PREV`. | PASS. This is the A2J-A leave correction, still present. |

## Suites, reported separately

| Suite | Result | Evidence |
|---|---|---|
| Production `check_code` | 0 errors, 0 `tbb`-related errors. `verify.py` SHA-256 `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`. | `results/suites/check_code.log` |
| `count_tbb.py` | `tbb_tbh_count 0` | `results/suites/count_tbb.log` |
| `emu_slice` | 43/43, exit 0 | `results/suites/emu_slice.log` |
| Scale and seed | 44/44, exit 0 | `results/suites/a2ja2_g6d_scale_seed.log` |
| Frozen G5C-2, seven-lab script | 81 PASS, 3 FAIL, total 84. Failures: `tap wrap to melody`, `back on turing`, `focus evolve`. Process exit 1. | `results/suites/a2ja2_g5c2_interact.log` |
| Eighth-lab G5C-2 | 85/85, FAIL 0, exit 0 | `results/suites/a2ja2_g5c2_8lab.log` |
| A2J-A lifecycle harness | Exit 0. Rows above. Elapsed 768.2 s. | `results/sl/` |
| Native Apply, full harness | 257/258 in 1761 s, process exit 1. The one failure is `identity_aba` dying in the harness before any firmware check of the re-imported sample: `Fat32._lookup('/Samples/a2h_multi.wav')` returned `None` because that run’s `sd.img` was an empty card in a separate `VPLAY_DIR`. Every other check passed. | `results/apply/apply_full.log`, JSON SHA-256 `e6f324eb3a074dd2471dc9071751316f0127cde91d59201374255a3bb60d7497` |
| `identity_aba` on the card that holds the fixtures | 9/9, exit 0, 571 s. Stock Delete Unused, then re-import. The file bytes were `a2e_rhy_clean`. Slot moved 17 to 19. Pointers changed (`0x80ac2f7c` to `0x80ae043c`). `aba` false. Analysis `PREV` with 7 events matching that PCM. | `results/aba/identity_aba.log` |

The three frozen-suite failures are the same three A2J-A and A2F recorded on the eight-lab image. The seventh Top tap lands on Audio. They are the compatibility difference of running the seven-lab script against an eight-lab firmware. The eighth-lab script, which checks the Audio title and then wraps, passed 85/85 on this same container. 81/84 is not combined with 85/85. The Apply 257/258 is not combined with the identity_aba 9/9.

Allocation and recovery checks inside the full Apply log, all PASS: `failed_analysis` (5), `partial_failure` (8), `partial_failure_page_edge` (4). The allocation line `no Audio lab allocation outside the analysis` reports `(1256, 0)` on every case that records it, including `l16_edges`, the scale cases, and `chord_destination`. `rollover_wrap` records the one 1,256-byte session and, after a millis wrap, a new 1,256-byte session. That wrap behavior is the existing residual, not a new leak from this phase.

`source_changed_after_preview` toasts “Stale preview” and writes nothing. That case changes the pool frame count. It is the tuple check. It is not the in-place PCM hole in SI3.

### Original 49-case staleness suite

That total is not a separate process. The six C2-A hard-subset names in this full log:

| Case | PASS lines | FAIL lines |
|---|---|---|
| `l16_edges` | 15 | 0 |
| `policy_replace` | 15 | 0 |
| `stale_destination` | 4 | 0 |
| `stale_note_only` | 4 | 0 |
| `source_changed_after_preview` | 4 | 0 |
| `isolation` | 6 | 0 |

48 labeled PASS lines, 0 FAIL. That is the same labeled count A2J-A reported. C2-A’s 49/49 added the shared fixture-import setup check. That setup check passed in this run: all ten fixtures were in the pool before the cases. This phase did not launch a second process whose summary line is `49/49`.

### `emu_slice` expectation

The image version string is `1.3.0-FreePlay0.2h`, from `CFW_VERSION_STRING` in the G6D `target.h` that built A2J-A. A first run pointed `emu_slice.py` at `/tmp/a2ja-out/target.json` with no `target.h` beside it, so the expected string fell back to the profile default `1.3.0-cfw1` and that one check failed (42/43). The saved log is the re-run with `target.h` present. The image was not edited. The historical assertion in the repo suite was not weakened.


## Commands

```
python3 research/audio_lab_c2a/tools/c2a_verify_static.py /tmp/a2ja-out /tmp/a2ja2-check
PYTHONPATH=/tmp/freeplay-g6d/cfw/tools python3 research/audio_lab_c2s/tools/count_tbb.py /tmp/a2ja-out
python3 cfw/tests/emu_slice.py /tmp/a2ja-img/a2ja_session.ppf /tmp/a2ja2-emu-target/target.json rt1062
VPLAY_DIR=/tmp/a2f-genesis-emu/a2ja VPLAY_SNAP=/tmp/a2f-genesis-emu/a2ja/boot.snap \
  python3 research/g5c_2/diagnostics/g5c2_interact.py /tmp/a2ja-img/a2ja_session.ppf
VPLAY_DIR=/tmp/a2f-genesis-emu/a2ja VPLAY_SNAP=/tmp/a2f-genesis-emu/a2ja/boot.snap \
  python3 research/g6d/diagnostics/g6d_scale_seed.py /tmp/a2ja-img/a2ja_session.ppf
VPLAY_DIR=/tmp/a2ja2-g8 VPLAY_SNAP=/tmp/a2ja2-g8/boot.snap \
  python3 research/g5c_2/diagnostics/g5c2_interact_a2ja8.py /tmp/a2ja-img/a2ja_session.ppf
VPLAY_DIR=/tmp/a2ja-vplay python3 research/audio_lab_a2ja2/tools/a2ja2_source.py \
  /tmp/a2ja-img/a2ja_session.ppf --out /tmp/a2ja2-results/si
VPLAY_DIR=/tmp/a2ja-vplay python3 research/audio_lab_a2ja/tools/a2ja_lifecycle.py \
  /tmp/a2ja-img/a2ja_session.ppf --out /tmp/a2ja2-results/sl
VPLAY_DIR=/tmp/a2ja2-apply-vplay python3 research/audio_lab_a2i/tools/a2i_native_apply_vdev.py \
  /tmp/a2ja-img/a2ja_session.ppf \
  --a2e-fixtures /tmp/a2e-fixtures --a2h-fixtures /tmp/a2h-fixtures \
  --out /tmp/a2ja2-results/apply
VPLAY_DIR=/tmp/a2ja-vplay python3 research/audio_lab_a2i/tools/a2i_native_apply_vdev.py \
  /tmp/a2ja-img/a2ja_session.ppf \
  --a2e-fixtures /tmp/a2e-fixtures --a2h-fixtures /tmp/a2h-fixtures \
  --only identity_aba --out /tmp/a2ja2-results/aba
```

The eighth-lab file is the existing temporary copy under the G6D tree. It was not committed over the frozen suite. The G5C-2 and scale commands were run from `/tmp/freeplay-g6d` because those scripts resolve fixtures from their own tree. The SI and SL commands were run from `/tmp/a2ja2-repo`. Output directories in the running shell were under `/tmp/a2ja2-results/` and then copied here. The PPF was not committed.
