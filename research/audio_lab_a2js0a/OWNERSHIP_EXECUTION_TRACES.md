# Ownership execution traces

No PO scenario was executed as a new run. Sample bytes were not read. No retention was injected. Existing artifacts are cited as historical.

| ID | Scenario | Status | What exists |
|---|---|---|---|
| PO1 | Loaded sample, no playback | NOT_TESTED | Boot and import snapshots show the arena cursor at `0x81ffee80` and remaining `0x1180`. They do not record voice `RD_ACTIVE` |
| PO2 | Voice begins playback | NOT_TESTED | The note-on store into `RD_DATA` was not isolated |
| PO3 | Voice completes playback | NOT_TESTED | One static exit stores `reader+0x18` and does not store `+0x1c` |
| PO4 | Transport stop with a possible leftover pointer | NOT_TESTED | Firmware notes say Stop does not end a sample voice |
| PO5 | Audition starts and stops | NOT_TESTED | No audition gesture in the traces in hand |
| PO6 | Several voices, one sample | NOT_TESTED | `cfw_voice_heads` can match more than one track to one `ch[0]`. Not executed |
| PO7 | Sample replacement | Historical, not this phase | A2J-A2 `identity_aba` saw `0x80ac2f7c` become `0x80ae043c`. The cursor was not read |
| PO8 | Delete Unused | Historical, not this phase | A2G removed pool entries 1–12 after the session was cancelled. The cursor was not read |
| PO9 | Destructive sample edit | NOT_TESTED | No editor store was isolated |
| PO10 | Project transition | NOT_TESTED | The harness has no project-open gesture. `load_samples` fills the open project. `delproj` deletes project folders and does not replace `/workspace` |
| PO11 | Acquisition while playback is active | NOT_TESTED | The voice loop is a static reader. It was not run against `GA_RUN` |
| PO12 | Cancel during acquisition | Historical, not this phase | A2J-A2 SI10: `GA_RUN`, then Back, then `GA_CANCELLED`, no further Audio Lab PCM load, 10 stock mallocs, sbrk `0x2005ca4c` |

The snapshot read is reproducible and does not execute firmware:

```
python3 - << 'PY'
import pickle, zlib, struct
p = '/tmp/a2ja-vplay/a2ja_session.ppf.a2h.boot.snap'
d = pickle.load(open(p, 'rb'))
dtcm = zlib.decompress(d['mem'][0x20000000])
def r(a):
    return struct.unpack_from('<I', dtcm, a - 0x20000000)[0]
print(hex(r(0x20004d10)), hex(r(0x20004d14)), hex(r(0x20004d18)))
PY
```

Observed: `0x60076be8 0x81ffee80 0x1180`.

The next trace, not run here, reads those two data words across one import, one Delete Unused, one playback, and one project load, and places a write watch on the sample span without loading the span into the research process. A watch that never fires is still one run. It is not a proof that no other build writes.
