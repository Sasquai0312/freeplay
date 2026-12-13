# Linked resource report

The offline image was built to test the leave-boundary correction. It was deleted after the measurements in `LIFECYCLE_REGRESSION_RESULTS.md`. It was not packaged and it is not an install candidate. The frozen container `d2a869cb623dbdb2ccc78bd52b79581dc97c25f579350710341859c46c987100` remains the owner diagnostic artifact.

## Build

```
P1ASR_KEEP_PPF=1 bash research/audio_lab_p1asr/tools/p1asr_build.sh present WORK OUT
```

| Item | Value |
|---|---|
| Mode | `present`, codegen `irmerge` |
| Clang | Ubuntu clang 18.1.3 |
| Provenance time | `2026-12-13T01:40:11Z` (6:40 PM America/Phoenix, December 12, 2026) |
| Repo HEAD recorded by the build | `3633242bfc49bc21a705fb1155110662dd32e043` |
| Inject applied in the build worktree | `research/audio_lab_p1asr/tools/p1asr_inject.py` |
| `verify.py` SHA-256 | `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d` |
| Stock SHA-256 | `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |
| Build report SHA-256 | `b7b9ee88152c888f681deb53d1d76610b5793fec92da5d7f87dfccd0017efe1f` |
| Container SHA-256 | `e514569d0f32e650200e50b7b23418b8ecba23f41221fdc0e3bf1be108422d65` |
| Container size | 4,270,862 bytes |
| Payload length | 1,505,908 bytes |
| Payload SHA-256 | `3f6929770bdb7e52ceed9f09f2a046f43ba89f8504af39acadc34d6a1458311c` |
| Version string in the payload | `1.3.0-FreePlay0.2h` |
| `Audio Lab` string in the payload | absent |
| `check_code` | 0 errors |

The build recorded HEAD before this phase's documentation commit. The inject source committed with this phase is the inject the build applied.

## Extension and reserve

| Image | Extension | Usable ceiling | Margin | Reserve |
|---|---:|---:|---:|---:|
| Frozen diagnostic | 61,436 | 63,488 | 2,052 | 2,048 |
| This offline build | 61,456 | 63,488 | 2,032 | 2,048 |

The usable ceiling is 65,536 minus the 2,048-byte reserve. The extension grew by 20 bytes. The margin fell by 20 bytes to 2,032. The reserve is still 2,048 because 61,456 is below 63,488.

`tbb`/`tbh` count remains 19. Sites on this build:

```
0x60192494 0x601924de 0x60192926 0x60192a0a 0x60192ce4
0x60194934 0x601958b4 0x6019591e 0x60195930 0x601967c6
0x60196f1a 0x60198dd2 0x6019b830 0x6019beca 0x6019c166
0x6019c7d0 0x6019c8e6 0x6019ca3c 0x6019d8d4
```

## Type-9 path

| Symbol | Address |
|---|---|
| `cfw_wave_render` | `0x6018d19d` |
| Thumb jump to Genesis render | `0x6018d20e` `THM_JUMP24` |
| `cfw_genesis_render` | `0x6019d011` (section `0x6019d010`) |
| `cfw_genesis_enter` | `0x6019b211` |
| `cfw_genesis_tick` | `0x6019b311` (section `0x6019b310`, 0x88 bytes) |

The jump target is `cfw_genesis_render`. Presentation in the flush audit is one `DISP_REFRESH` and one `cfw_genesis_render`, with FLUSH 0 and type-7 begin 0.

## Frozen C2-A

`git diff cf73079b8c874903039c9542d7430ddce1dce9f3 -- research/audio_lab_c2a` is empty.
