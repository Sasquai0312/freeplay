#!/usr/bin/env python3
"""One Generate on the reproduced image with an injected 592-byte null.

The injection skips fw_malloc_r. It is not heap exhaustion.
The self-branch hook stops the observation. It is not a firmware exception.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [
    os.path.join(ROOT, 'research', 'audio_lab_a2jh1b', 'tools'),
    os.path.join(ROOT, 'cfw', 'vdev'),
    os.path.join(ROOT, 'cfw', 'tests'),
    os.path.join(ROOT, 'research', 'g5c_2', 'diagnostics'),
]

import a2jh1b_ui as ui  # noqa: E402

PPF = sys.argv[1]
SPIN = 0x600AD6A0
OPEN_AFTER = 0x600AA8E6
OUT = os.path.join(HERE, '..', 'evidence', 'ui_generate_injection.json')


def main():
    syms = {}
    for line in open(os.path.join(os.path.dirname(PPF), 'link.map')):
        parts = line.split()
        if len(parts) == 2 and parts[0].startswith('0x'):
            syms[parts[1]] = int(parts[0], 16) & ~1
    base = open('/tmp/a2jh1a-gar/s64.gar', 'rb').read()
    ui.prepare_card(base)
    lab = ui.Lab(PPF, syms['cfw_sample_get'])
    tempo, _ = lab.tempo()
    if abs(tempo - 120.0) > 0.05:
        lab.set_tempo(120.0)
    lab.open_audio(64)
    if not lab.in_audio():
        row = {'class': 'actual UI', 'error': 'not in audio lab', 'view': lab.view()}
        _save(row)
        return
    lab.configure(64)
    lab.act('generate_before_injection', lambda: lab.press(ui.BTN_CLICK, after_ms=700))
    before = lab.preview()
    # A matching GA_DONE snapshot does not open the file again.
    match_ops = len(lab.ops)
    lab.act('generate_while_snapshot_matches', lambda: lab.press(ui.BTN_CLICK, after_ms=300))
    match_opens = [hex(lr) for k, lr in lab.ops[match_ops:] if k == 'open']
    # 110 BPM fails the tempo binding, so the next Generate calls fw_file_open.
    lab.set_tempo(110.0)
    after_tempo = lab.preview()
    mark_ops = len(lab.ops)
    mark_frees = len(lab.frees)
    mark_skip = len(lab.malloc_skipped)
    spin = {'n': 0, 'pc': None, 'ms': None}
    opened = {'n': 0}

    def on_spin(v):
        if spin['n'] == 0:
            spin['n'] = 1
            spin['pc'] = hex(v.pc() & ~1)
            spin['ms'] = getattr(v, 'ms', None)
            v.stopped = 'observation stop at branch-to-self'
            v.mu.emu_stop()

    def on_after(v):
        opened['n'] += 1

    lab.vp.hook_addr(SPIN, on_spin)
    lab.vp.hook_addr(OPEN_AFTER, on_after)
    lab.malloc_fail = 0x250
    err = None
    try:
        lab.act('generate_injected_592', lambda: lab.press(ui.BTN_CLICK, after_ms=400))
    except Exception as exc:
        err = str(exc)
    row = {
        'class': 'actual UI Generate, injected fw_malloc_r null for 592 bytes',
        'generate_before': lab.rows[-2]['name'] if len(lab.rows) >= 2 else None,
        'matching_generate_opens': match_opens,
        'preview_before_tempo': before,
        'preview_after_tempo_before_click': after_tempo,
        'preview_after': lab.preview(),
        'audio_after': lab.audio(),
        'view_after': lab.view() if lab.h.base else {},
        'malloc_skipped': [(hex(sz), hex(lr)) for sz, lr in lab.malloc_skipped[mark_skip:]],
        'opens_this_click': [hex(lr) for k, lr in lab.ops[mark_ops:] if k == 'open'],
        'closes_this_click': [hex(lr) for k, lr in lab.ops[mark_ops:] if k == 'close'],
        'frees_this_click': [(hex(sz), hex(lr)) for sz, lr in lab.frees[mark_frees:]],
        'open_continued': opened['n'],
        'spin': spin,
        'pc': hex(lab.vp.pc() & ~1),
        'stopped': lab.vp.stopped,
        'run_error': err,
        'fil_free_592_this_click': any(sz == 0x250 for sz, _lr in lab.frees[mark_frees:]),
    }
    _save(row)
    print(json.dumps(row, indent=2))


def _save(row):
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w') as f:
        json.dump(row, f, indent=2)


if __name__ == '__main__':
    main()
