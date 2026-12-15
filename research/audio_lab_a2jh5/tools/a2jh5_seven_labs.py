#!/usr/bin/env python3
"""H5-A02..A08: enter each Genesis lab via Top cycling and exercise Generate."""
from __future__ import annotations
import json, os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT/'research'/'audio_lab_a2jh1f'/'tools'),
                str(ROOT/'research'/'audio_lab_a2jh1b'/'tools'),
                str(ROOT/'research'/'audio_lab_a2jh2'/'tools'),
                str(ROOT/'cfw'/'vdev'), str(ROOT/'cfw'/'tests'),
                str(ROOT/'research'/'g5c_2'/'diagnostics')]
import a2jh2_common as h2, g5c2_interact as gi, a2jh1b_ui as ui, a2jh1f_lifecycle as life

WORK = os.environ.get('A2JH5_WORK', '/tmp/a2jh5-work')
OUT = Path(__file__).resolve().parents[1] / 'evidence'
LABS = [
    (0, 'H5-A02', 'Melody Lab'),
    (1, 'H5-A03', 'Euclidean Lab'),
    (2, 'H5-A04', 'Arpeggiator'),
    (3, 'H5-A05', 'Turing Machine'),
    (4, 'H5-A06', 'Markov Melody'),
    (5, 'H5-A07', 'Mutation Lab'),
    (6, 'H5-A08', 'Chord Progression Lab'),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    os.environ['VPLAY_DIR'] = WORK
    life.WORK = ui.WORK = h2.WORK = WORK
    ui.SRC_SNAP = f'{WORK}/proto.boot.snap'
    ui.SRC_IMG = f'{WORK}/sd.img'
    h2.PPF = f'{WORK}/PlayPlus_FreePlay_01.ppf'
    rows = []
    for idx, hid, name in LABS:
        lab = h2.boot_lab(hid, open_audio=True, length=64)
        ok_goto = lab.h.goto_lab(idx)
        lab.locate()
        cur = lab.h.u8(gi.OFF_LAB)
        texts = lab.h.texts()[-8:]
        lab.press(ui.BTN_CLICK, after_ms=1000)
        lab.s.run_ms(1200)
        view = lab.view()
        functional = (ok_goto and cur == idx and lab.h.wmode() == gi.WMODE_GENESIS
                      and (view.get('prev_valid') == 1 or view.get('nev', 0) > 0 or view.get('st') == 1))
        rows.append({
            'id': hid, 'name': name, 'result': 'PASS' if functional else 'FAIL',
            'lab': cur, 'goto': ok_goto, 'view': view, 'texts': texts,
        })
        print(hid, rows[-1]['result'], 'lab', cur, 'nev', view.get('nev'), 'valid', view.get('prev_valid'), flush=True)
    (OUT / 'seven_labs.json').write_text(json.dumps(rows, indent=2) + '\n')
    return 0 if all(r['result'] == 'PASS' for r in rows) else 1


if __name__ == '__main__':
    raise SystemExit(main())
