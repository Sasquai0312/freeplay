# C3-R2 net replacement resource report

The question is whether a file reader fits when it replaces native PCM acquisition. Every reader candidate was linked on top of the combined subtraction (R4). The span is the ground truth. Object text from the C3-R stub (888 bytes) is not used as the requirement.

## Result

| Model | Span | Versus A2J-A (63,284) | Versus the ceiling (63,488) |
|---|---:|---:|---:|
| R4 subtraction only | 63,128 | −156 | 360 bytes of margin remain |
| R5 general RIFF walk | 63,912 | +628 | 424 bytes over |
| R6 general walk, step-only keep | 63,908 | +624 | 420 bytes over |
| R7b restricted envelope | 63,892 | +608 | 404 bytes over |
| R7 canonical PCM16 | 63,744 | +460 | 256 bytes over |

The smallest linked replacement is the canonical layout at 63,744 bytes. It needs 256 more bytes than the permitted span. The protected reserve was not reduced. These images were shredded.

No measured replacement fits.

## What the subtraction actually recovered

| Change | Span effect | Section evidence |
|---|---:|---|
| R2, PCM loads only | −4 | `genesis_audio_step` 808 → 788 (−20). `genesis_audio_begin` 440 → 456 (+16). The fail-closed guard and the memset consume most of the removed interleave. |
| R3, pointer identity only | −108 | `same_source` 66 bytes removed. `do_apply` 1,092 → 1,072. `generate_audio` 396 → 384. `step` 808 → 788. `begin` 440 → 464. |
| R4, both | −156 | Combined span is 44 bytes smaller than adding the R2 and R3 deltas, because the two edits share the step body. |
| R6 versus R5, step-only `gc_keep` | −4 | Measured again because the step body changed. The historical 44-byte saving does not transfer. |

The 808-byte step is mostly the inlined rhythm engine. That engine is shared analysis and stays. Native PCM acquisition is not a large removable block.

## What the reader added, versus R4

| Reader | Span versus R4 | `begin` | `step` | `cancel` | Named helpers |
|---|---:|---:|---:|---:|---|
| R5 general | +784 | 456 → 996 (+540) | 748 → 828 (+80) | 16 → 36 (+20) | `read_full` 62, `skip_bytes` 54, `close_fil` 20, `zero_fil` 16, path 21 |
| R7b envelope | +764 | 976-byte begin | reader step | 36-byte cancel | `skip_bytes` present |
| R7 canonical | +616 | 456 → 868 (+412) | 748 → 828 (+80) | 16 → 36 (+20) | no `skip_bytes` section |

Section sums move with the spans (R5 section sum 63,847, R7 section sum 63,679). The remaining 65 bytes on the reader images, and 70 bytes on R0, are alignment padding inside the span. Static helper suffixes such as `.text.say.262` shifted when the reader object was merged. Those are existing UI helpers with new local-linkage names, not new product features.

`genesis_audio_get` stays 156 bytes. Its allocation immediate changes from `0x4E8` (1,256) to `0x558` (1,368) on the reader images. That growth is heap, reported in `PERSISTENT_RAM_AND_HEAP_REPORT.md`, and is not part of the span.

## Symbols that remain

On every reader image:

- `genesis_audio_begin`, `genesis_audio_step`, `genesis_audio_cancel`, `genesis_audio_get`, `genesis_audio_source_matches`
- `alr_init` and `alr_process` inlined into begin and step
- `hash_dest`, `audio_retire_done`, `generate_audio`, `do_apply`
- `read_full`, `close_fil`, `zero_fil`, and the path string `/AudioLab/source.wav`
- `skip_bytes` on the general and envelope models only

`same_source` is absent from R3 onward. `cfw_sample_get` remains in the image because `audio_binding_ok` still re-reads the pool rate. Begin on the reader models does not call it.

## Dependency change

Reader models add calls to `fw_file_open`, `fw_file_read`, and `fw_file_close`. Those calls sit after the fail-closed guard. A run of these images returns before the calls. The models do not execute native filesystem operations, do not set `prev.valid`, and do not call Apply.

## Corrections against the C3-R stub

The linked model checks PCM format tag 1, 1 or 2 channels, 16-bit samples, rate 8,000 through 96,000, block alignment equal to channels times 2, and byte rate equal to rate times block alignment. Data size must be a positive multiple of the block, at most 10,000,000 frames, and inside the remaining RIFF bytes. RIFF size must be in 4 through 16 MiB. Odd chunk sizes include the pad byte in the overflow check. A short read and a read that returns more than requested both fail. The general walk allows at most 32 chunks, rejects a data chunk before `fmt`, rejects a second `fmt`, and caps extra `fmt` bytes at 256.

## Build command

From the C3-R2 worktree, with `WORKDIR` and `OUTDIR` absent:

```text
STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf G6D_GIT=/tmp/freeplay-g6d \
  bash research/audio_lab_c3r2/tools/c3r2_build.sh MODE WORKDIR OUTDIR
```

`MODE` is `r0`, `r2`, `r3`, `r4`, `r5`, `r6`, `r7`, or `r7b`. The script applies the A2J-A patch sequence, copies the measurement body, links with `irint` and `-fno-jump-tables`, records the span, hashes the container, and shreds it. `C2A_KEEP_PPF` was left unset.

Merged-object `tbb` and `tbh` count is 0 on every image. That scan matches the method that agreed with `count_tbb.py` on the C3-R reproduction. `count_tbb.py` itself was not re-run here. It disassembles a reconstructed full image and takes several minutes. The production link does not use `ld.lld` (`CFW_SKIP_LLD=1`).

## Verifier literals on the general-walk image

`check_code` was run on R5 with the production verifier (`30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`). It reported two errors and zero `tbb` errors. The run took 640 seconds and finished at 7:33 PM America/Phoenix on December 13, 2026.

| Address | Literal | What it is |
|---|---|---|
| `0x6019abd0` | `0x17700` (96,000) | Upper sample-rate bound in `genesis_audio_begin` |
| `0x6019aee4` | `0x1fffe` (131,070) | Compiler mask for a 16-bit channel count times two, in `genesis_audio_step` |

The verifier treats a 4-byte pool constant between `0x10000` and `0x100000` as an unresolved address. Both values are numeric bounds. A verifier-clean encoding would park them in read-only data. That move is a few bytes and was not applied. It does not close the 256-byte shortfall. R6, R7, and R7b were not submitted to `check_code`.

## Historical candidates left alone

`c2noj` (drop every `gc_keep`), jump tables, selective LFO no-jump, `c1noj`, a reserve cut, and lab removal were not rebuilt. Their rejecting conditions have not changed. R6 remeasured step-only `gc_keep` because the step body is new. Its independent effect is 4 bytes.
