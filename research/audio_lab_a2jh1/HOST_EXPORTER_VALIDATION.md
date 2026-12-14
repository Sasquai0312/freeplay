# Host exporter

`tools/gar_export.c` is a research command-line program. It links the existing S1 rhythm engine, quantizes with the same step formula the Audio Lab used (`rate * 15 / bpm`, nearest step, first onset wins), and writes one 80-byte GAR1 file. It is not a companion application and it has no graphical interface. It was used to build the integration fixture and to reject bad configurations.

## Command

```
clang -I research/audio_lab_a2c/include -O2 -Wall -Wextra -Werror \
  research/audio_lab_a2jh1/tools/gar_export.c \
  research/audio_lab_a2f/src/al_rhythm_s1.c -o /tmp/a2jh1-export -lm
/tmp/a2jh1-export --self-test
/tmp/a2jh1-export WAV DEST STEPS SENS_PCT BPM_X10
```

`--self-test` builds three records the checker must reject: phrase length 0, a nonzero tail with a recomputed hash, and velocity 200 with a recomputed hash. It printed `self_test PASS`.

A steps value of 0 is rejected before analysis (`rejected configuration`, exit 2). Non-canonical WAV input is rejected by the 44-byte PCM16 reader. The exporter also refuses a record that its own checker will not accept.

## Fixtures

| Input | SHA-256 | Configuration | Occupied steps | Record SHA-256 |
|---|---|---|---|---|
| `/tmp/a2e-fixtures/a2e_rhy_clean.wav` | `92d4097485b86b9af948a06f75d7984a5b59a143ba1ea385b8c68208262cc17b` | 64 steps, sens 55, tempo 120.0 | 2:127 4:126 6:126 8:126 10:126 12:126 14:126 | `6c69fcdf0e750c5f7ca6a7c6beeedc8096a2017163d46ff680d81e92b1e3d158` |
| `/tmp/a2h-fixtures/a2h_multi.wav` | `8007e6582ad8dcf958fc67a9a9bd1c25045789460e5e9861e4d3c5a5bb740e9e` | 64 steps, sens 55, tempo 120.0 | 2:127 6:114 10:102 13:127 | `d2d3b4a99ea567240e775766a441e89b30ee237da72573a37a750b8c66b2ded2` |

The clean fixture at tempo 90.0 (`bpm_x10` 900) occupied different steps: 2:127 3:126 5:126 6:126 8:126 9:126 11:126. The same file at sensitivity 15 and at sensitivity 95, both at tempo 120.0, occupied the same steps as sensitivity 55. That is a property of these two files and this engine setting. The exporter still writes the requested percent, and the device loader will not treat one percent as another.

The clean record is the file placed at `/AudioLab/source.gar` on the disposable emulator card.
