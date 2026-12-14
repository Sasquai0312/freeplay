# Evidence index

Stock image: `/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf`, SHA-256 `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876`, base `0x60030000`.

Disposable card: `/tmp/a2js0c-vplay/sd.img`, copied from `/tmp/a2js0b-vplay/sd.img`. Boot snapshot: `/tmp/a2js0b-vplay/stock.boot.snap`. Gamma was added only on the copy. The dialog snapshot `/tmp/a2js0c-vplay/dialog.snap` is a memory snap of that session and is not in git.

Runs were on 13 December 2026, from 4:47 PM to 5:01 PM America/Phoenix.

## Commands

From `/tmp/a2ja2-repo`, with the stock PPF and the S0B snapshot present:

```
python3 research/audio_lab_a2js0c/tools/a2js0c_lifecycle.py
python3 research/audio_lab_a2js0c/tools/a2js0c_dialog_shot.py
python3 research/audio_lab_a2js0c/tools/a2js0c_confirm.py
```

`a2js0c_lifecycle.py` imports bb_long, cc_new, and probe, runs Delete Unused, and attempts the save question without the No key. That attempt does not load a project.

`a2js0c_dialog_shot.py` imports bb_long and saves the save-prompt snapshot.

`a2js0c_confirm.py` restores that snapshot, presses button 3 (No), highlights `/Gamma`, and presses button 9 (Open).

`a2js0c_project_load.py`, `a2js0c_dialog.py`, and `a2js0c_open.py` are the earlier attempts. They press the wrong keys and do not load a project. `results/save_prompt.png` is the frame that shows Yes on button 0 and No on button 3.

Disassembly used `cfw/tools/imgtool.py` on the stock PPF. `dis START +LEN` is the length form.

## Files

| File | What it holds |
|---|---|
| `BASELINE_PROVENANCE.md` | Accepted decisions, commits, stock hash, carried S0B findings |
| `INTERNAL_SAMPLE_STORAGE_MAP.md` | Pool fields, placer `0x600ca5fc`, removal `0x600c9f50` |
| `MULTIPLE_SAMPLE_IMPORT_TRACE.tsv` | PL1, PL2, playback hashes and write splits |
| `DELETE_AND_REUSE_TRACE.tsv` | Tail deletion, cursor rewind, probe reuse |
| `PROJECT_LOAD_EXECUTION_TRACE.tsv` | No, Open, Gamma01, same pointer, new hash |
| `PROJECT_LIFECYCLE_AUDIT.md` | Narrative of placement, delete, and the load |
| `PCM_WRITE_DESTINATION_TRACE.tsv` | CPU stores versus host SD writes |
| `PROJECT_TRANSITION_REACHABILITY.md` | Menu entries, and what was not executed |
| `ACQUISITION_BOUNDARY_ASSESSMENT.md` | Why a pointer is not a snapshot |
| `FROZEN_ARTIFACT_AVAILABILITY.md` | Search, remaining inputs, no rebuild |
| `ACCEPTANCE_GATE_MATRIX.md` | SOC1–SOC13 and PL1–PL13 |
| `NEXT_PHASE_RECOMMENDATION.md` | Decision and the single next action |
| `results/lifecycle.json` | Machine record of PL1–PL11 |
| `results/confirm.json` | Machine record of the Gamma load |
| `results/dialog_shot.json` | bb_long identity at the moment the prompt was snapshotted |
| `results/save_prompt.png` | Yes on the upper side key, No on the lower |
| `results/after_no.png` | Browser after No, question gone |
| `results/gamma_highlighted.png` | `/Gamma` highlighted, Open on the right soft key |
| `results/after_open.png` | Pattern screen titled Gamma01 |

## Hashes of the disposable payloads

| WAV | Frames | PCM SHA-256 |
|---|---|---|
| aa_short.wav, also stored as Gamma's `000 gamma.wav` | 800 | `a0aa500fae18361e762b7ec42f670a9497c0be899b6e0742976f37535fda3f78` |
| bb_long.wav | 1500 | `2f6e1596bd5ded49dbadd6a3744f8f5be82eea660e2c09edeab51c06a369557e` |
| cc_new.wav | 400 | `5b5c82e1e448f04f1fa9692533a470a6e09dbb9c8d9a7a2922533298738d92a6` |
| probe.wav | 2048 | `23ab465ea251756cf54279da7002ad0f35e84cb8ff1531bb4211b48e20061445` |

## Limitations

- Stock firmware only. No Audio Lab code executed.
- The frozen PPF was not recovered and was not rebuilt.
- One project load. No second transition. No voice pointer held across the load.
- The PCM slide for a sample deleted from the middle of the pool was not executed.
- CPU program counter for the Gamma load's 576 byte stores was not logged. The byte count, the host count, and the resulting hash were.
- The emulator audio callback is a host call, not an IRQ. Playback results are not hardware results.
- Hashes were computed only while a pool row still named the span.
