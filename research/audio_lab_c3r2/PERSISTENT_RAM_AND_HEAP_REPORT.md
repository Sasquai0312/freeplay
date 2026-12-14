# C3-R2 persistent RAM and heap

Categories are reported separately. The 592-byte native `FIL` request is a heap allocation inside `fw_file_open`. It is not executable storage and it is not part of the extension span.

## Linked executable span

| Image | Span | Padding inside the span | Read-only path constant |
|---|---:|---:|---|
| R0 baseline | 63,284 | 70 | none added |
| R4 subtraction | 63,128 | 66 | none added |
| R5 general reader | 63,912 | 65 | `.rodata.SRC`, 21 bytes, `/AudioLab/source.wav` |
| R7 canonical reader | 63,744 | 65 | same 21-byte path |
| R7b envelope | 63,892 | 65 | same 21-byte path |

The extension linker rejects writable and BSS sections. An attempt to place the wrapper in extension BSS failed the link (`writable/bss section .bss.fil not allowed`). The measurement model does not add extension RAM.

## Session storage

`genesis_audio_get` encodes the allocation size as an immediate.

| Image | Immediate | Session bytes |
|---|---|---:|
| R0, R2, R3, R4 | `mov.w r1, #0x4E8` | 1,256 |
| R5, R6, R7, R7b | `mov.w r1, #0x558` | 1,368 |

The extra 112 bytes are `u8 fil[0x70]` at the end of `struct genesis_audio`, after `buf`. 1,368 − 1,256 = 112, so the field did not pick up extra tail padding in this layout. The same immediate is the bound of the zeroing loop in `genesis_audio_get`. The function stays 156 bytes.

`genesis_ui` holds a pointer to the session. `dest_fp_hash`, the preview, and the recovery flag stay in `genesis_ui`. The wrapper was not placed over those fields. `sizeof(genesis_ui)` is unchanged at 3,216.

## Native file wrapper storage

The 112-byte session field is the persistent wrapper storage for the measurement model. `fw_file_open` still requests 592 bytes from the heap at runtime when it runs. The measurement images return before that call. The 592-byte request remains a deployment cost of the firmware function and is not counted in the span.

## Heap allocation requirements

| Request | Bytes | When |
|---|---:|---|
| Audio Lab session, baseline and subtraction images | 1,256 | `genesis_audio_get` |
| Audio Lab session, reader models | 1,368 | `genesis_audio_get` |
| Native `FIL` inside `fw_file_open` | 592 | only if open is reached |

Historical allocation-failure tests expect the pair `(1256, 0)`. A reader image would request 1,368 instead. Those tests were not re-run, and the reader images were not executed.

## Temporary streaming storage

The pull writes at most 1,024 bytes into `a->buf`, which is the existing `GA_CHUNK * 2` buffer. No second 1,024-byte buffer was added.

## Stack

Prologue sizes from the linked objects. These are the compiler's frame setup, not a runtime high-water mark.

| Function | R0 | R5 general reader | R7 canonical |
|---|---|---|---|
| `genesis_audio_begin` | 5 integer registers and 8 double registers | 10 integer registers, 2 double registers, and `sub sp, #0x48` (72 bytes of locals) | baseline-shaped prologue plus one extra stacked register. No 72-byte allocation in the prologue. |
| `genesis_audio_step` | 10 integer registers and 13 double registers | 10 integer registers and 12 double registers | same shape as R5 |
| `genesis_audio_cancel` | no stack adjustment | `sub sp, #4` for the fail-closed local | same as R5 |

The 72-byte allocation on the general-walk begin is the header and chunk scratch. The canonical begin reads one 44-byte header without that prologue allocation.

## Alignment

Span padding is 70 bytes on R0, 66 bytes on R4, and 65 bytes on the reader images. It is included in every span above. The session field itself added no extra tail padding beyond the 112-byte wrapper.
