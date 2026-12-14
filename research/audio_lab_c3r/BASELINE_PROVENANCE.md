# C3-R baseline provenance

This phase accepts `A2JF0A_NATIVE_STREAMING_IO_OFFLINE_SUPPORTED`. File-based acquisition stays proposed. `AUDIO_LAB_SNAPSHOT_ARCHITECTURE_APPROVED` stays in force. A2J-S1, A2J-B, and A2J-C stay unauthorized. P2 stays BLOCKED.

## Frozen commits

| Baseline | Commit | Role in this phase |
|---|---|---|
| Frozen C2-A | `cf73079b8c874903039c9542d7430ddce1dce9f3` | Selected image mode `c2noj_keep`. Not moved. |
| A2J-A implementation | `b964341e8635642cece9f521f7dd39a164791278` | Session-lifecycle patch on that mode. Production sources and the A2J-A build inputs are unchanged at the F0A tip. |
| A2J-F0A research | `30e29d7692a154841265f8e688a40e7fb7eccdcd` | Parent of this branch. Research only. |
| G6D integration tree | `5fbdddf9c755f8a3c8cc57de5d6688840e7ad01c` | Worktree source for the offline link. |
| A2I integration pin recorded by the build | `2e400d50024f0291aa9afc13631dd3b2134d3c8f` | Recorded in provenance. |
| C2-S tip recorded by the build | `de6c777f46ea665882e361c99cc2054a8bd6338e` | Recorded in provenance. |

`git diff --stat b964341e HEAD -- . ':(exclude)research'` is empty. The same comparison restricted to `research/audio_lab_a2ja`, `research/audio_lab_a2i`, `research/audio_lab_a2f`, `research/audio_lab_a2c`, and the C2-S inject and `count_tbb` scripts is empty. The firmware inputs of A2J-A are the inputs of this rebuild.

## Historical image

The A2J-A build of 13 December 2026, 7:15 PM America/Phoenix (`2026-12-13T02:15:21Z`) recorded:

| Field | Value |
|---|---|
| Mode | `c2noj_keep`, codegen `irint` |
| `repo_head` recorded then | `cf73079b8c874903039c9542d7430ddce1dce9f3` |
| Extension span | 63,284 bytes, `0x60190b00` through `0x601a0234` |
| Feature ceiling | 63,488 bytes |
| Feature margin | 204 bytes |
| Reserve | 2,048 bytes |
| Report SHA-256 | `891ac926cfb0d1818ee80ab72aebf3fcfe797b22c9f824dd5638f19aab704993` |
| Container SHA-256 | `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c` |
| Link map SHA-256 | `667c5ba9555ddc44824f8d3ad8e7588e6d7bebaa8214d5a73279ea9162df2f39` |
| `rt1062.bin` SHA-256 | `4cb2cbcd6768f19fab78c0143ee39f600e32da728da7baaf33c778c46031045b` (15,910 bytes; this is not the extension) |
| Patch JSON SHA-256 | `81c254655e96321fb4413cf3333921f0516befd8858d18246cacc66130186933` |
| `verify.py` SHA-256 | `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d` |
| Stock PPF SHA-256 | `535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876` |
| `tbb` / `tbh` | 0 |
| Container file | Not present in `/tmp/a2ja-out`. The historical provenance line is `no_ppf=1`. The build script writes that field as the count of remaining `*.ppf` files, so this reproduction does not treat the historical `1` as the shred result. |

## Toolchain

| Tool | Version |
|---|---|
| Clang | Ubuntu clang 18.1.3 (1ubuntu1), target `x86_64-pc-linux-gnu` when hosted; firmware target below |
| LLD | Ubuntu LLD 18.1.3 |
| `opt`, `llvm-link`, `llvm-objdump` | Ubuntu LLVM 18.1.3 |
| Capstone | 5.0.7 |

Firmware CPU flags from `cfw/targets/playplus-1.3.0/target.json`: `-target thumbv7em-none-eabihf -mcpu=cortex-m7 -mfloat-abi=hard`.

`CFLAGS` in `cfw/tools/build.py`: `-mthumb -Oz -ffreestanding -fno-builtin -fno-pic -fno-exceptions -fno-unwind-tables -fno-asynchronous-unwind-tables -ffunction-sections -fdata-sections -fno-common -fshort-enums -std=c11 -Wall -Wextra -Werror`.

Adopted extra flag: `CFW_EXT_CFLAGS=-fno-jump-tables` on both the C-to-bitcode step and codegen. `CFW_EXT_CODEGEN=irint`. `CFW_SKIP_LLD=1`. The image layout is `link.py`. `ld.lld` in this tree is an `-O0` crosscheck, and the build skips it. That skip does not change the linked bytes.

## Resource categories, kept separate

| Category | Bytes | What it is |
|---|---|---|
| Extension | 63,284 | Linked executable span |
| Feature margin | 204 | Room under the 63,488 ceiling |
| Reserve | 2,048 | Required, not available to features |
| Session | 1,256 | Existing Audio Lab object |
| Streaming buffer | 1,024 | Existing `buf[GA_CHUNK * 2]` |
| `FIL` allocation | 592 | Runtime heap request inside `fw_file_open`. Not executable space. |
| File wrapper | 112 | Persistent caller-owned object (`0x70`). Not in the session today. |

## What this phase did not move

No production source, verifier, reserve, allocator, or interrupt mask was edited. No flashable container is retained. PRs #1 through #5 stay open and unmerged.
