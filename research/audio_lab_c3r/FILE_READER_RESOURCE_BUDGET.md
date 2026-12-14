# C3-R file-reader resource budget

The reader is not implemented and is not linked. The numbers below are an object-size experiment plus the resource categories already measured. They are not a definitive executable size.

## Object experiment

Source: `research/audio_lab_c3r/tools/reader_size_stub.c`. SHA-256 `cf1be9de144116f8c89753a4dbbc86c7940f30f219634a2995c78e0e354cac53`.

The stub calls `fw_file_open`, `fw_file_read`, and `fw_file_close` as externs, walks RIFF chunks, checks a PCM16 shape, skips other chunks, reads at most 1,024 bytes, calls `alr_process`, and has cancel and publish functions. It was compiled and not executed. It is not correct as a parser: `reader_open` calls `pcm16_ok` for the format chunk with a size argument of 2, so that call does not check the data-chunk length. The data-chunk call site passes the chunk size. Do not treat the stub as a specification.

```text
clang -target thumbv7em-none-eabihf -mcpu=cortex-m7 -mfloat-abi=hard \
  -mthumb -Oz -ffreestanding -fno-builtin -fno-pic -fno-exceptions \
  -fno-unwind-tables -fno-asynchronous-unwind-tables -ffunction-sections \
  -fdata-sections -fno-common -fshort-enums -fno-jump-tables -std=c11 \
  -c research/audio_lab_c3r/tools/reader_size_stub.c -o /tmp/c3r-reader.o
```

Object SHA-256 `edbc92669bc6fd427c32a2e7474f2bec2b21a38417548a54a0d0ecf6a6935082`.

## Object text, not a linked delta

| Symbol | Bytes | Role in the stub |
|---|---:|---|
| `reader_open` | 464 | Open, RIFF walk, format check, find data |
| `reader_tick` | 132 | Bounded read and `alr_process` |
| `pcm16_ok` | 76 | PCM16 shape check |
| `read_full` | 64 | Read loop, each call capped at 1,024 |
| `skip_chunk` | 60 | Skip a chunk, including an odd pad byte |
| `reader_cancel` | 48 | Cancel and close |
| `reader_publish` | 24 | Publish only from the done phase |
| `fail` | 20 | Mark failure and close |
| Text sum | 888 | Sum of those `.text.*` sections |

`.ARM.exidx.*` is 8 bytes per function in the object. The production link script discards `.ARM.exidx*`. Those 64 bytes are not expected in the image. `.comment`, `.ARM.attributes`, and `.llvm_addrsig` are not image payload. `llvm-size -A` reports a total of 2,235 because it adds exidx, bss, and those extra sections. That total is not an executable size.

## Other categories, still separate

| Item | Object evidence | Firmware meaning |
|---|---|---|
| Path | `.rodata.SRC` is 21 bytes, the literal `/AudioLab/source.wav` | One documented path. Not in the session. |
| Wrapper | `wrap` is 112 bytes at offset `0x0c` of `.bss..L_MergedGlobals` | The persistent `0x70` object. The merged bss symbol is 124 bytes because it also holds `phase`, `rate_ok`, `channels`, and `data_left`. |
| Scratch | `.bss.scratch` is 1,024 bytes | A sizing artifact. The design target is the existing session buffer of 1,024 bytes, not a second buffer. |
| Heap | No allocator code in the object | `fw_file_open` still requests 592 bytes at runtime. That request is not executable space. |
| Session | Not in this object | The existing 1,256-byte session stays. The wrapper is not inside it today. |

## Capacity against the current margin

The current feature margin is 204 bytes. The stub text is 888 bytes. If that text were placed without shrinking, the excess over the margin would be 684 bytes. This phase did not link the stub, so 684 is the unchanged-object excess, not a measured link delta and not a required size.

Linking can come out smaller if the existing image outlines or folds some of these sequences, or larger if calls, literals, and alignment grow. Two observations bound the optimism:

- The reproduced image has 0 duplicate function bodies of eight or more instructions, so identical-function folding has nothing to delete.
- The current span is already 70 bytes above the sum of its section sizes because of alignment. A new set of sections can add padding of that kind.

`step_keep` recovers 44 bytes and is not adopted. Even if it were, the margin would be 248 and the unchanged-object excess would be 640 bytes. That is still the same kind of estimate.

Retiring the pointer loads inside `genesis_audio_step` was identified by A2J-F0A as small next to a reader, and it was not measured here. `genesis_audio_step` is 808 bytes and includes the rhythm engine, which stays. This budget does not subtract those 808 bytes.

## Uncertainty

The linked executable cost of a real reader is unmeasured. The object text says the current 204-byte margin does not hold this stub. How far short a linked reader would be is not known to a single number. It is known that no measured, behavior-preserving candidate recovers on the order of that text.
