# Evidence index

Decision: `A2JA_SESSION_LIFECYCLE_PARTIAL`. A2J-B should not begin until the owner reviews that result. P2 stays blocked. No image from this phase is an install candidate.

| File | Contents |
|---|---|
| `BASELINE_PROVENANCE.md` | Frozen C2-A `cf73079b8c874903039c9542d7430ddce1dce9f3`, P1B-R `afdbe237a37d4a571b6c24dee870a6c4e4abb613`, diagnostic disposition, corrected image hashes |
| `P1B_OWNER_CLARIFICATION.md` | Original rollback table plus the owner clarification |
| `SESSION_LIFECYCLE_MAP.md` | Session versus widget, retained fields, visit sequence |
| `SESSION_STATE_TRANSITIONS.tsv` | Preconditions, trigger, states, ownership, invalidation |
| `SOURCE_IDENTITY_AUDIT.md` | What the pool tuple can and cannot distinguish |
| `STALE_ANALYSIS_REPRODUCTION.md` | SL1–SL12 plus the held-`GA_DONE` probes, frozen and corrected |
| `SESSION_INVALIDATION_POLICY.md` | Leave, binding, Apply, usability |
| `LIFECYCLE_REGRESSION_RESULTS.md` | `check_code`, emu 43/43, Apply 263/263, G5C-2, scale 44/44 |
| `ALLOCATION_IMPACT_REPORT.md` | No extension allocation on leave, session stays 1,256 bytes |
| `LINKED_RESOURCE_REPORT.md` | 63,284 bytes, margin 204, reserve 2,048, `tbb` 0 |
| `ACCEPTANCE_GATE_MATRIX.md` | JA1–JA11 |
| `A2JB_RECOMMENDATION.md` | Why A2J-B waits |
| `src/a2ja_session.patch` | The lifecycle edit. SHA-256 `2bbd4574215a29080724556e3fabfcab029f5915a094d5f8ccc4037a5851220d` |
| `tools/a2ja_build.sh` | `c2noj_keep` build plus this patch |
| `tools/a2ja_lifecycle.py` | SL harness |
| `results/frozen/` | Frozen C2-A traces. Summary SHA-256 `7e4f98a390981238a4df76e5d65d2ea6cea734384d25598c522d99df7e5c5d9c` |
| `results/corrected/` | Corrected traces. Summary SHA-256 `e0f0ca157c87d7792c8a5560cb856c884aedc865f78f65a80623effd7de9abb3` |
| `results/suites/` | `check_code`, `emu_slice`, G5C-2, eighth-lab G5C-2, scale/seed |
| `results/apply/a2i_native_apply.json` | 263/263. SHA-256 `20a8c702d0de9015440bcbb7950fa6c96274ec9b3fed7bf39b450f82564467d8` |
| `results/apply/apply_full.log` | Console log. SHA-256 `8c579475cab78b76466b07043f1147df666e9fec903a584b16e3b6c29d3fea4f` |

## Image hashes

| Image | SHA-256 |
|---|---|
| Frozen C2-A container | `4485aa14846ca020181290f01e0e5e18a3cb4b4ade790a75e64f78da09fb70e0` |
| Corrected container | `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c` |
| `verify.py` | `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d` |

The corrected container was built at 7:15 PM America/Phoenix on 12 December 2026 (2026-12-13 02:15:21 UTC). The Apply run finished at 8:20 PM America/Phoenix (2026-12-13 03:20 UTC). Both containers were emulator inputs and are not in this commit.

## Commands

```
C2A_KEEP_PPF=1 bash research/audio_lab_a2ja/tools/a2ja_build.sh c2noj_keep /tmp/a2ja-wt /tmp/a2ja-out
python3 research/audio_lab_c2a/tools/c2a_verify_static.py /tmp/a2ja-out /tmp/a2ja-wt
python3 research/audio_lab_c2s/tools/count_tbb.py /tmp/a2ja-out
VPLAY_DIR=/tmp/a2h-vplay python3 research/audio_lab_a2ja/tools/a2ja_lifecycle.py \
  /tmp/a2ja-frozen/c2noj_keep.ppf --out results/frozen
VPLAY_DIR=/tmp/a2ja-vplay python3 research/audio_lab_a2ja/tools/a2ja_lifecycle.py \
  /tmp/a2ja-img/a2ja_session.ppf --out results/corrected
```

Suite commands are in `LIFECYCLE_REGRESSION_RESULTS.md`.

## Pull request

Creating the pull request against `cursor/audio-lab-c2a-controlled-adoption` was refused: the GitHub account must be a collaborator. The branch is on the remote. Compare:

https://github.com/Sasquai0312/freeplay/compare/cursor/audio-lab-c2a-controlled-adoption...cursor/audio-lab-a2ja-session-lifecycle-3a35
