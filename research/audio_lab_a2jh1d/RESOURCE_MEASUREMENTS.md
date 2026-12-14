# Resource measurements

Baseline relink and corrected relink used the same script. Clang and LLD 18.1.3. `verify.py` SHA-256 `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`.

Corrected relink finished `2026-12-14T06:19:47Z` (11:19 PM America/Phoenix, December 13, 2026).

| Quantity | Baseline | Corrected |
|---|---|---|
| Extension span | 62,840 (`0x60190b00..0x601a0078`) | 62,856 (`0x60190b00..0x601a0088`) |
| Executable delta | | +16 |
| Permitted span | 63,488 | 63,488 |
| Feature margin | 648 | 632 |
| Protected reserve | 2,048 | 2,048 |
| Persistent session | 84 | 84 |
| FIL payload | 592 | 592 |
| `tbb` / `tbh` | 0 | 0 |
| `genesis_audio_load` | 468 bytes at `0x6019a8a8` | 484 bytes at `0x6019a8a8` |
| `genesis_audio_load` stack | `sub sp, #0x104` | the same `sub sp, #0x104` |
| `genesis_heap_fits` | 104 bytes at `0x6019a74c` | unchanged |
| `generate_audio` | 348 bytes | 348 bytes, moved +16 |
| `invalidate` | 54 bytes | 54 bytes, moved +16 |
| `do_apply` | 1,128 bytes | 1,128 bytes, moved +16 |
| `hash_dest` | 128 bytes | 128 bytes, moved +16 |

The only section whose size changed is `.text.genesis_audio_load`. Sections after it moved by 16 bytes. No additional persistent allocation was added. The session request is still `movs` of `0x54` in `genesis_audio_get`.

Corrected artifact hashes:

| Artifact | SHA-256 |
|---|---|
| `snapshot_load.c` | `1f53506d10fa75f4531bdae3e7be75c79f19571ecc6d622825b4f2da71fd2772` |
| `genesis_ui.c` | `f326e673be64fb46c0d0fb8b5a1381c485101a1d8e470371913c941abd985400` |
| `genesis_audio.c` | `12fa68e873615b2aea01baf8bc4b3405ecafda4f0fbe5adc20fdd680e87bdcbf` |
| Link report | `0d48287b45c625e321c2d4ee865a78de9d6f6d1e051b045f09d73b7267f765b0` |
| Container | `3840fb65d8532c4ae0740f0d2310cd7480b196f4bd584c5979b0e758e25e08cb` |
| Link map | `b23c3ecb75fd9d607d044648d4ce9483d4908a5f4b0fd266719d237d3a358054` |

## Production verifier

```bash
python3 -u research/audio_lab_c2s/tools/c2s_verify_static.py \
  /tmp/a2jh1d-fix-out /tmp/a2jh1d-fix-wt
```

`check_code_errors 0`. `tbb_related_errors 0`. Log SHA-256 `8ef83c6a233310ee253a56b07d8e9c699344525776229d163b8d77be856aee4d`. The log is `evidence/check_code.txt`. `emu_slice` was not started.

The 63,488-byte ceiling was not raised. The 2,048-byte reserve was not reduced. Containers were shredded after the runs and are not committed.
