# A2J-H0 net executable resource report

Spans are the linked extension size from `0x60190b00`. Every container was shredded. `no_ppf=0` is the remaining `.ppf` count. Merged-object `tbb` and `tbh` counts are 0. `count_tbb.py` was not re-run.

| Candidate | Span | Versus H0 | Margin under 63,488 |
|---|---:|---:|---:|
| H0 A2J-A | 63,284 | 0 | 204 |
| H1 analysis removed | 61,872 | −1,412 | 1,616 |
| H2 rhythm record | 62,232 | −1,052 | 1,256 |
| H3 event record | 62,356 | −928 | 1,132 |

The rhythm-record model fits. Its margin is 1,256 bytes, which is 1,052 bytes more than the adopted image. The event-record model fits with 1,132 bytes of margin. Both margins are larger than the 256-byte shortfall of the canonical on-device WAV reader. This phase does not assign any of that margin to a future safety-code budget.

## Where the bytes went

On H1, `genesis_audio_step` fell from 808 bytes to 14, and `genesis_audio_begin` fell from 440 to 8. `same_source` (66) is gone. `generate_audio` fell from 396 to 308 and still calls `cfw_sample_get` and `gen_buf_push`. `do_generate` stayed 5,392. `hash_dest` stayed 128. Those section changes account for the span drop. The 808-byte step was not deleted as a blind block: the engine calls and the engine translation unit were removed, and the stub that remains is 14 bytes.

H2 adds 360 bytes to H1. The loader is inlined into `genesis_audio_begin`, which grows from 8 bytes to 348. H3 adds 484 bytes to H1, and begin grows to 452. Static helper suffixes such as `.text.say.257` are existing UI helpers with new local names.

## Fail-closed

`a2jh0_load_rhythm` and `a2jh0_load_events` return before the file calls because a stack volatile is zero. `genesis_audio_begin` then stores `GA_ERR_READ` again, including on the path where the loader would have returned success. The images were not executed. They do not set `GA_DONE`, do not set `prev.valid`, and do not call Apply.

## Verifier

Production `check_code` on H2 reported 0 errors and 0 `tbb` errors. The verifier file SHA-256 is `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`. The run started at 7:44 PM and finished at 7:55 PM America/Phoenix on December 13, 2026 (632 seconds). The log is `evidence/h2_check_code.txt`.

H0 was not re-verified, because appending to its report would change the reproduced digest. H1 and H3 were not submitted. The emulator, Apply, staleness, scale, seed, G5C-2, eighth-lab, allocation, and recovery suites were not re-run. H2 returns `GA_ERR_READ` before a file call, so an acquisition failure on it is the measurement guard. A clean `check_code` on that image is not adoption and is not a behavioral pass.

## Command

```text
STOCK_PPF=/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf G6D_GIT=/tmp/freeplay-g6d \
  bash research/audio_lab_a2jh0/tools/a2jh0_build.sh MODE /tmp/a2jh0-wt-MODE /tmp/a2jh0-out-MODE
```

`MODE` is `h0`, `h1`, `h2`, or `h3`. The output directory and the worktree must not already exist. `C2A_KEEP_PPF` was left unset.
