# FIXTURE_RECOVERY — A2J-H1G3A

## Required procedure

1. Copy disposable SD (prefer `/tmp/a2jh1f-vplay/sd.img`).
2. Place the intended GAR **before** snapshot (`s64.gar` / `s16.gar` / wipe).
3. `stage.stage(ppf, None, proto.boot.snap, keep_sd=True)` on **that same PPF**.
4. UI tests must **not** call `prepare_card` with a different GAR after loading the snap (FAT cache in restored RAM will disagree with host SD writes).

Helper: `tools/make_matched_snap.py`.

## Harness changes

- No assertion weakening.
- No firmware edits.
- Documented Lab construction that skips `life.boot`'s unconditional `prepare_card(s64.gar)` when the snap already encodes the fixture.

## Gate GA04

**PASS** — trustworthy matched-snap path restored.
