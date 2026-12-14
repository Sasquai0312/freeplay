# A2J-H1A baseline provenance

Decision: `A2JH1A_HYBRID_UI_APPLY_PARTIAL`

This phase did not change the prototype. The image under test is a relink of A2J-H1 source `163310b14d476bcebd70e71461b1b787b7175943`.

## Accepted baselines

| Phase | Revision | Role |
|---|---|---|
| A2J-A | `b964341e8635642cece9f521f7dd39a164791278` | Preserved. Not rebuilt |
| A2J-H0 | `f6658d2baf4cf33c6bf24f99d7ea09cd46749705` | Preserved. Not rebuilt |
| A2J-H1 | `163310b14d476bcebd70e71461b1b787b7175943` | Source of this prototype |

Authorizations preserved: `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED`, `HYBRID_RHYTHM_SNAPSHOT_PROTOTYPE_APPROVED`. Production adoption remains unauthorized. A2J-S1, A2J-B, A2J-C, and P2 were not implemented.

## Relink

Command, from `/tmp/a2ja2-repo`:

```
C2A_KEEP_PPF=1 STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf \
  G6D_GIT=/tmp/freeplay-g6d \
  bash research/audio_lab_a2jh1/tools/a2jh1_build.sh /tmp/a2jh1a-wt /tmp/a2jh1a-out
```

| Item | Value |
|---|---|
| When | 8:48 PM America/Phoenix, December 13, 2026 (`2026-12-14T03:48:04Z`) |
| Compiler | Ubuntu clang 18.1.3 |
| Linker | Ubuntu LLD 18.1.3 |
| Stock container | `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |
| G6D tree | `5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c` |
| `genesis_audio.c` | `12fa68e873615b2aea01baf8bc4b3405ecafda4f0fbe5adc20fdd680e87bdcbf` |
| `snapshot_load.c` | `9ed840d7c9845f1c582edfd62c9cf5c9a069aec43256e6c8d90d73cb596ac587` |
| `genesis_ui.c` | `acab2bd3be14b1de92d581fed0090d27b91921fffa19179707cc52dd2538e6e5` |
| `verify.py` | `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d` |
| Extension span | 62,832 bytes |
| Report SHA-256 | `00a14d7c43949f401f5ee4ece17bd077129bfa054de7c9eb7c6c55184e26f7c8` |
| Container SHA-256 | `02af177b161c4813e0edb4d7a5816abad207048d3c363b4f9167366dc9f8b6e8` |
| Link map SHA-256 | `6375754f9f03748858a1fb3ec2ff79cc0641d0f679317959e5be5844d9275ee7` |
| Merged TBB/TBH | 0 |

Those three artifact hashes and the span match the recorded A2J-H1 measurements. Feature margin remains 656 bytes (`63,488 - 62,832`). The protected reserve remains 2,048 bytes. No correction was applied, so the margin was not spent.

The container was kept only so the emulator and `check_code` could read it. It is not a firmware package and is not committed. After those runs it was removed with `shred -u`. The hash above is the record.

## Boot snapshot

`/tmp/a2jh1a-vplay/proto.boot.snap`, saved 8:53 PM America/Phoenix, December 13, 2026 (`2026-12-14T03:53:47Z`).

A stock snapshot cannot open Genesis. The extension registers the menu in RAM at boot. The harness restores this prototype snapshot and then drives buttons. `boot.fnnames` was stubbed because `rebuild/export/functions.tsv` is not in the tree. That stub only names progress output.

Project tempo on the booted image was already 120.0. Tempo changes later in the traces are fixture writes of the project float. Genesis has no tempo control.

## What A2J-H1 had already shown, and what this phase executed

A2J-H1's controlled calls established file acquisition, record validation, snapshot publication, and the event helper. They did not execute the UI preview builder or native Apply. Those paths are not counted as prior passes.

This phase presses Generate and Apply. It does not call `genesis_audio_load` or `genesis_audio_event_word` from the harness.
