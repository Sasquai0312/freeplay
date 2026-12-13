# Lifecycle regression results

The frozen image reproduces the hardware reopen failure. The corrected image clears the arm on leave and paints a new line only after a new Shift+Top. The historical 14/14 suite was not modified and still does not reopen Genesis.

Times below are America/Phoenix on December 12, 2026. The build provenance stamp `2026-12-13T01:40:11Z` is 6:40 PM Phoenix.

## Frozen image, before the correction

Image: `/opt/cursor/artifacts/PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf`

Container SHA-256 `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100`.

```
VPLAY_DIR=/tmp/p1asr-vplay python3 research/audio_lab_p1br/tools/p1br_lifecycle_repro.py \
  /opt/cursor/artifacts/PlayPlus_FreePlay_Genesis_P1_Diagnostic.ppf \
  --out research/audio_lab_p1br/results/frozen
```

Result file SHA-256 `de3ff73d54bf8a6afcbf00e417f84e369dfcaafb80fa84eb7cb1f0d3b173ffc9`.

`reproduces_hardware_stale_line` true. After Back, `diag_valid` stayed 1, count 17, largest 54108, `lit` 0, object `0x2004d670`. Reopen painted `n17 f57048 L54108Y` with no new Shift+Top.

The `lines` field also records `need MIDI`, because that panel string starts with `n`. The stale flag requires `diag_valid` and a collected line. On this image the collected lines on reopen include the heap line.

## Corrected image

Built from P1B `3633242bfc49bc21a705fb1155110662dd32e043` with `research/audio_lab_p1asr/tools/p1asr_inject.py` applied by the present-mode build. The image files were deleted after these measurements. They are not an install candidate.

Container SHA-256 `e514569d0f32e650200e50b7b23418b8ecba23f41221fdc0e3bf1be108422d65`.

Payload length 1,505,908. Payload SHA-256 `3f6929770bdb7e52ceed9f09f2a046f43ba89f8504af39acadc34d6a1458311c`.

```
P1ASR_KEEP_PPF=1 bash research/audio_lab_p1asr/tools/p1asr_build.sh present WORK OUT
```

`WORK` and `OUT` must not already exist. The boot snapshot name is the PPF basename plus `.boot.snap` under `VPLAY_DIR`. Reusing the frozen snapshot under the name `PlayPlus_FreePlay_01.ppf.boot.snap` would boot the wrong image. The runs below copied the build to `p1br_offline_lifecycle.ppf` so the snapshot name was distinct.

```
VPLAY_DIR=/tmp/p1asr-vplay python3 research/audio_lab_p1br/tools/p1br_lifecycle_repro.py \
  p1br_offline_lifecycle.ppf --out research/audio_lab_p1br/results/corrected
```

Result file SHA-256 `57a8676b3a722c35029e32d41d45f6f0168fc88a12440f66d73ff0c90dff5eac`.

| Tag | wmode | lit | diag_valid | count | largest | heap line | mallocs in window |
|---|---:|---:|---:|---:|---:|---|---:|
| entered | 7 | 1 | 0 | 0 | 0 | absent | 28 |
| capture | 7 | 1 | 1 | 17 | 54108 | `n17 f57048 L54108Y` | 0 |
| repeat | 7 | 1 | 1 | 17 | 54108 | `n17 f57048 L54108Y` | 0 |
| after_back | 0 | 0 | 0 | 0 | 0 | absent | 10 |
| after_leave_ticks | 0 | 0 | 0 | 0 | 0 | absent | 0 |
| reopened | 7 | 1 | 0 | 0 | 0 | absent | 2 |
| recapture | 7 | 1 | 1 | 17 | 54108 | `n17 f57048 L54108Y` | 0 |
| invalid_head | 7 | 1 | 1 | 0 | 0 | `heap bad` | 0 |

Object address stayed `0x2004d670`. `reproduces_hardware_stale_line` false. Reopen's collected text was `need MIDI` only. Recapture restored the emulator line. Poking the free-list head to 1 and pressing Shift+Top painted `heap bad`.

The 10 mallocs on Back match the ordinary leave window measured in P1AS-F. The following 200 ms, after the arm was already clear, allocated 0. Capture, repeat, recapture, and the invalid-metadata paint allocated 0.

## Repeated exit and reentry

`research/audio_lab_p1br/tools/p1br_flush_audit.py` scenario `R_reopen_twice` captures twice, leaves, opens, leaves, and opens again.

| Visit | diag_valid | heap line in that open's display window |
|---|---:|---|
| First reopen | 0 | absent (`need MIDI` matches the `n` filter only) |
| Second reopen | 0 | absent |

Final `diag_valid` after the second open is 0. Extension-LR malloc count for the whole scenario is 0. Type-7 begin is 0. `sniprintf` was entered twice in that long navigation window. Those two calls are not type-7 begin, and the capture, redraw, and invalid-metadata windows have `sniprintf` 0.

## Presentation, invalid metadata, FLUSH, type-7

Flush audit SHA-256 `da66578c0851c3e979a45f01bed826d5e84da1d02c37565f96a37695e96c09b4`.

Hooks: stock `DISP_REFRESH` `0x600ab134`, `FLUSH` `0x600ab350`, type-7 begin `0x600b43c8`, `sniprintf` `0x601517e0`, `_malloc_r` `0x60150bf4`, operator new `0x600ad664`, new thunk `0x600aab64`, deletes `0x601546d8` and `0x601509ec`, plus this image's `cfw_genesis_render` `0x6019d011` and `cfw_genesis_tick` `0x6019b311`. No `UC_HOOK_MEM_WRITE`.

| Scenario | malloc | new | delete | ext-LR malloc | FLUSH | type-7 | sniprintf | refresh | genesis render | diag_valid |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Idle 400 ms | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Encoder redraw | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 0 |
| Shift+Top presentation | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 |
| Leave after capture | 10 | 19 | 6 | 0 | 1 | 0 | 0 | 18 | 1 | 0 |
| Invalid free-list head | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 |

Presentation paints `n17 f57048 L54108Y`. Free-list head stays `0x2004541c` and sbrk end stays `0x2005ca4c` across that window. Invalid metadata paints `heap bad`.

The one FLUSH in the leave window is `view_close`, which flushes the display manager before it destroys the widget. The presentation window's FLUSH count is 0. Paint stays REFRESH then the type-9 render. Type-7 begin stays 0 in every window. The 10 leave mallocs have stock link registers (`0x600e9e7e`, `0x600ad670`, `0x600e9e94`, `0x600e9eaa`, `0x600e9ec0`). sbrk end stays `0x2005ca4c`. Free-list head moves to `0x20042fe0`, the same ordinary-leave movement recorded in the P1AS-F audit.

## Suites on the corrected image

| Suite | Result | Log |
|---|---|---|
| Host heap probe | `test_heap_probe_host: ok` | `research/audio_lab_p1asr/tests/test_heap_probe_host.py` |
| `check_code` | 0 errors | `results/check_code.txt` SHA-256 `17893ee81656eaba3fd2dbe9ed2a1e27614b18691c8e1ca9faf8e77bbcdd1ee8` |
| `emu_slice.py` with the build worktree `target.json` | 43/43 | `results/emu_slice.txt` |
| Historical activation suite | 14/14 in 17 s | `results/activation/activation.json` SHA-256 `453c301a9341381d76e19df4dc046e105a5fc03924c95b593f681f989eff5aa8` |
| G5C-2 | 84 pass, 0 fail | `results/genesis_emu/g5c2.log` |
| Scale/seed | 44/44 | `results/genesis_emu/scale.log` |
| `verify.py` | SHA-256 unchanged `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d` | |

The 14/14 run used the same script as the historical suite. Its last check is still `wmode != 7`. The reopen evidence is the lifecycle and flush traces above, not the 14/14 count.

Activation capture on this image: line `n17 f57048 L54108Y`, largest 54108, fits 1, extension-LR malloc during the capture phase empty.

G5C-2 and scale used `VPLAY_SNAP` pointing at the corrected image's own boot snapshot.
