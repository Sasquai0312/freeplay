# Baseline provenance

A2J-H1D starts from the A2J-H1C research tip and relinks the unchanged A2J-H1B image before the preflight edit.

| Item | Value |
|---|---|
| A2J-H1B commit | `b4b9b31802dfa09f4403c15767a603ea0aa79a62` |
| A2J-H1C commit | `1245b7a146c381610deca9af1ff640d7a7ba7250` |
| A2J-H1C pull request | [#13](https://github.com/Sasquai0312/freeplay/pull/13) |
| This branch | `cursor/audio-lab-a2jh1d-file-allocation-preflight-3a35` |
| Accepted prior decision | `A2JH1C_NATIVE_FILE_ALLOCATION_NONRETURN_DIAGNOSED` |
| Preserved decisions | `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED`, `HYBRID_RHYTHM_SNAPSHOT_PROTOTYPE_APPROVED` |

Pull requests 1 through 13 were not modified.

## Unchanged image

```bash
C2A_KEEP_PPF=1 STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf \
  G6D_GIT=/tmp/freeplay-g6d \
  bash research/audio_lab_a2jh1/tools/a2jh1_build.sh \
  /tmp/a2jh1d-wt /tmp/a2jh1d-out
```

Relink finished `2026-12-14T06:19:20Z` (11:19 PM America/Phoenix, December 13, 2026). Clang 18.1.3. Build exit 0. `verify.py` SHA-256 `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`. Stock image SHA-256 `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876`. Provenance `repo_head` was `1245b7a146c381610deca9af1ff640d7a7ba7250`.

| Artifact | SHA-256 |
|---|---|
| `genesis_ui.c` | `f326e673be64fb46c0d0fb8b5a1381c485101a1d8e470371913c941abd985400` |
| `genesis_audio.c` | `12fa68e873615b2aea01baf8bc4b3405ecafda4f0fbe5adc20fdd680e87bdcbf` |
| `snapshot_load.c` | `9ed840d7c9845f1c582edfd62c9cf5c9a069aec43256e6c8d90d73cb596ac587` |
| Link report | `3c59a5945a11d2de59bfca6e05c6982360d825a0a3a3491fa7a86757f9ff98db` |
| Container | `1260ec035835fbafc24f98430d2592abb71239ed5bbf49b2575d86a9e803c2af` |
| Link map | `d5a99913160c4a9c0318717dc453f7233346852ef335ad808d2ebbd37d2222bc` |

These match the frozen A2J-H1B container. Extension span 62,840 bytes. Margin 648. Reserve 2,048. Session 84. FIL request 592. Merged-object `tbb`/`tbh` count 0. The correction was not present in this link.
