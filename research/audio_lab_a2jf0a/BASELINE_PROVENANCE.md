# A2J-F0A baseline

## Accepted decisions

| Token | Role in this phase |
|---|---|
| `A2JF0_STREAMING_ENGINE_SUPPORTED_NATIVE_IO_PARTIAL` | Accepted. The host rhythm engine streams. Native file completion was the open question. |
| `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED` | Preserved. Architecture B is unchanged. File-based acquisition stays a proposal. |

A2J-S1, A2J-B, A2J-C, and P2 stay unauthorized. P2 remains BLOCKED. No production source was modified and firmware was not linked.

## Commits

| Baseline | Commit |
|---|---|
| A2J-A | `b964341e8635642cece9f521f7dd39a164791278` |
| A2J-S0C | `d36b18af648ccefa0f29075de1436fb11a9cb490` |
| A2J-F0 | `6ab278ddcc6b1a20d747831eb16280d74035118b` |

The short form `6ab278d` is that commit. This branch is `cursor/audio-lab-a2jf0a-native-file-validation-3a35`, created from it. Pull requests #1 through #4 were not modified.

## Image

Frozen implementation SHA-256 `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c` is still absent and was not rebuilt. Native execution used stock `PlayPlus_v1.3.0.ppf` SHA-256 `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876`, base `0x60030000`, and the stock boot snapshot `/tmp/a2js0c-vplay/stock.boot.snap`.

The card was a copy of `/tmp/a2js0c-vplay/sd.img` at `/tmp/a2jf0a-vplay/sd.img`. The fixture is the existing `/Samples/probe.wav`, 4140 bytes, SHA-256 `a647078cd29501962b775d6b5c2a039358d24ab81b51d6db09a53e5774a5ef9d`.

## Carried findings

The A2C rhythm engine result from A2J-F0 is unchanged and was not re-run. It did not use native file I/O. Native candidates exercised here are `fw_file_open` `0x600aa8d0`, `fw_file_read` `0x600aa920`, `fw_file_close` `0x600aa894`, and stock `disk_read` through `0x600bbcd0` into `0x600bbc08`.

## Commands

```text
python3 cfw/tools/imgtool.py /tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf 0x60030000 dis <addr> +<len>
python3 research/audio_lab_a2jf0a/tools/a2jf0a_read.py
```
