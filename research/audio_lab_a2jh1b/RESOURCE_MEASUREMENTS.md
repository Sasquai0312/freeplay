# Resource measurements

The baseline was relinked before the correction. The corrected image was relinked from the same script after the one installer edit. Compiler and linker are Clang and LLD 18.1.3. `verify.py` SHA-256 is unchanged: `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`.

| Quantity | Baseline | Corrected |
|---|---|---|
| Extension span | 62,832 (`0x60190b00..0x601a0070`) | 62,840 (`0x60190b00..0x601a0078`) |
| Executable delta | | +8 |
| Permitted span | 63,488 | 63,488 |
| Feature margin | 656 | 648 |
| Protected reserve | 2,048 | 2,048 |
| Persistent session | 84 | 84 |
| FIL request | 592 | 592 |
| `tbb` / `tbh` in the merged object | 0 | 0 |
| `generate_audio` | 340 bytes at `0x6019c364` | 348 bytes at `0x6019c364` |
| `generate_audio` stack | two pushes, no `sub sp` | the same prologue, no added `sub sp` |
| `invalidate` | 54 bytes at `0x6019acb4` | unchanged |
| `genesis_audio_load` | 468 bytes at `0x6019a8a8` | unchanged |
| `genesis_audio_get` | 76 bytes at `0x6019a7b4` | unchanged; still `movs r0, #0x54` |
| `hash_dest` | 128 bytes | 128 bytes, moved +8 |
| `do_apply` | 1,128 bytes | 1,128 bytes, moved +8 |

The only section whose size changed is `.text.generate_audio`. Sections after it moved by 8 bytes. `genesis_audio.c` and `snapshot_load.c` hashes are the A2J-H1 hashes.

Corrected artifact hashes:

| Artifact | SHA-256 |
|---|---|
| Worktree `genesis_ui.c` | `f326e673be64fb46c0d0fb8b5a1381c485101a1d8e470371913c941abd985400` |
| Link report | `3c59a5945a11d2de59bfca6e05c6982360d825a0a3a3491fa7a86757f9ff98db` |
| Container | `1260ec035835fbafc24f98430d2592abb71239ed5bbf49b2575d86a9e803c2af` |
| Link map | `d5a99913160c4a9c0318717dc453f7233346852ef335ad808d2ebbd37d2222bc` |

## Production verifier

```bash
python3 -u research/audio_lab_c2s/tools/c2s_verify_static.py \
  /tmp/a2jh1b-fix-out /tmp/a2jh1b-fix-wt
```

`check_code_errors 0`. `tbb_related_errors 0`. The imported `verify.py` is the worktree copy of the production verifier, hash `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`. Log SHA-256 `b9dfda72b1b927c0fcf047617feae0988b77747da4b99b88d88c4933bb4166e6`. The log is `evidence/check_code.txt`.

`emu_slice` was not started. The known hang in the emulator half of `c2s_verify_static.py` is unchanged. This run is the static half only.

The 63,488-byte ceiling was not raised. The 2,048-byte reserve was not reduced. No capacity optimization was performed. The container is shredded after the emulator runs and is not committed.
