# Regression results

Results below are from this prototype image unless a row says the run was historical. Historical counts are not new results. `emu_slice` was not started. `research/audio_lab_c2s/tools/c2s_verify_static.py` records that it hangs in this environment. The static half is `check_code`, which imports production `verify.py` unchanged.

Production verifier file SHA-256: `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`.

| Suite | This phase | Notes |
|---|---|---|
| Unchanged production `check_code` | PASS | 0 errors, 0 `tbb`-related errors. Finished `2026-12-14T03:27:06Z` (8:27 PM America/Phoenix). Log `evidence/check_code.txt` |
| Emulator slice | NOT_TESTED | Hangs here. Not started |
| Native Apply suite | NOT_TESTED | HJ24. Destination and recovery code is still in the image. It was not driven |
| Targeted staleness suite | NOT_TESTED | HJ21 is source inspection of the destination hash. No suite process |
| Scale and seed suite | NOT_TESTED | Audio grid does not use seed or scale. The other labs were not re-run |
| G5C-2 compatibility | NOT_TESTED | Not re-executed |
| Eighth-lab adaptation | NOT_TESTED | Not re-executed |
| Allocation-failure tests | PARTIAL | `genesis_heap_fits(0x10000000)` returned 0. The `fw_malloc_r` null path and `operator new` failure were not forced |
| Recovery-lock tests | NOT_TESTED | Preflight still returns `GEN_MIDI_ERR_RESTORE` when `g->recovery` is set. Not invoked |
| Retired native-PCM acquisition tests | Not applicable to this image | Those tests target `cfw_sample_get` streaming. This image does not do that. Their old pass counts are not results for this prototype |
| H2 `check_code` | Historical, 0 errors | Not a new run. Log remains under `research/audio_lab_a2jh0/` |

## Command

```
python3 research/audio_lab_c2s/tools/c2s_verify_static.py \
  /tmp/a2jh1-out-proto /tmp/a2jh1-wt-proto
```

The worktree must still contain the patched target. The script rebuilds the image from `PlayPlus_FreePlay_01.patch.json` plus the stock container at `/agent/repos/freeplay/PlayPlus_v1.3.0.ppf`. It does not need the prototype container to remain.

## Size evidence that the other labs are still linked

`do_generate` is 5,392 bytes, the same size recorded for the A2J-A image. That is evidence the lab switch was not deleted. It is not a behavioral pass for melody, arp, chord, or the evolution labs.

## Prototype checks that did run

The host exporter self-test, the two fixture exports, and the emulator rows in `NATIVE_TRANSFER_TRACE.tsv` are the new behavioral evidence. They are classified in that file. They are not the production Apply suite.
