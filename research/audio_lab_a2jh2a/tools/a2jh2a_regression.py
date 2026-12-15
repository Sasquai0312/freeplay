#!/usr/bin/env python3
"""A2J-H2A rollover ownership preservation regression (corrected image).

Uses production ownership chain (cfw_ram.pages → genesis → UI → session).
"""
from __future__ import annotations

import json
import os
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [
    str(ROOT / 'research' / 'audio_lab_a2jh2' / 'tools'),
    str(ROOT / 'research' / 'audio_lab_a2jh1f' / 'tools'),
    str(ROOT / 'research' / 'audio_lab_a2jh1b' / 'tools'),
    str(ROOT / 'cfw' / 'vdev'),
    str(ROOT / 'cfw' / 'tests'),
    str(ROOT / 'research' / 'g5c_2' / 'diagnostics'),
]

from a2jh2_common import (  # noqa: E402
    CFW_RAM,
    CFW_RAM_LAYOUT_EXPECTED,
    FW_MILLIS,
    GA_MAGIC,
    PAGES_SLOT,
    advance_across_wrap,
    boot_lab,
    chain,
    chunk,
    dump_json,
    forward_jump,
    free_heap_stats,
    hexify_chain,
    life,
    mod_live_probe,
    owned_objects,
    setup_env,
    sha256,
    tsv_write,
    ui,
    flows,
    gi,
)

OUT = Path(__file__).resolve().parents[1]
EV = OUT / 'evidence'
WORK = os.environ.get('A2JH2A_WORK', '/tmp/a2jh2a-corr-work')
PPF = os.path.join(WORK, 'PlayPlus_FreePlay_01.ppf')


def env():
    os.environ['A2JH2_WORK'] = WORK
    os.environ['VPLAY_DIR'] = WORK
    life.WORK = ui.WORK = WORK
    ui.SRC_SNAP = os.path.join(WORK, 'proto.boot.snap')
    ui.SRC_IMG = os.path.join(WORK, 'sd.img')
    EV.mkdir(parents=True, exist_ok=True)
    setup_env()


def boot(tag, open_audio=True, length=64):
    env()
    # boot_lab uses A2JH2_WORK via module; force paths
    import a2jh2_common as c
    c.WORK = WORK
    c.PPF = PPF
    return boot_lab(tag, open_audio=open_audio, length=length)


def row(id_, result, detail='', **extra):
    r = {'id': id_, 'result': result, 'detail': detail}
    r.update(extra)
    return r


def owners(lab):
    c = chain(lab)
    return {
        'chain': hexify_chain(c),
        'heap': free_heap_stats(lab),
        'owned': {hex(p): {'path': v[0], 'magic': v[1], 'chunk': v[2]} for p, v in owned_objects(lab)[0].items()},
        'mod': mod_live_probe(lab),
    }


def wrap_and_compare(lab, label):
    before = owners(lab)
    c0 = chain(lab)
    n_alloc0 = len(lab.allocs)
    n_new0 = len(getattr(lab, 'news', lab.allocs))
    ml0 = mod_live_probe(lab)
    # Capture millis for interrupt window: poke near wrap, probe before check completes
    lab.vp.w32(FW_MILLIS, 0xFFFFFFFF - 1500)
    # One insn window: after poke, before long run — predicate may already be false if alive high
    ml_mid = mod_live_probe(lab)
    lab.s.run_ms(4000)
    ml1 = mod_live_probe(lab)
    after = owners(lab)
    c1 = chain(lab)
    same_pg = c1['pg'] == c0['pg'] and c0['pg'] != 0
    same_ui = c1['ui'] == c0['ui']
    same_audio = c1['audio'] == c0['audio']
    cleared = c1['pages_field'] == 0 or (c0['pg'] and c1['pg'] != c0['pg'] and not same_ui)
    # Abandonment of previous owners
    aband = []
    for p, meta in before['owned'].items():
        addr = int(p, 16)
        ch = chunk(lab, addr)
        still = bool(ch and ch['in_use'])
        live = addr in (c1['pg'], c1['ui'], c1['audio'])
        if still and not live and addr in (c0['pg'], c0['ui'], c0['audio']):
            aband.append(p)
    new_allocs = lab.allocs[n_alloc0:]
    return {
        'label': label,
        'before': before,
        'after': after,
        'same_pg': same_pg,
        'same_ui': same_ui,
        'same_audio': same_audio,
        'cleared': cleared,
        'abandoned_core': aband,
        'new_allocs_after_wrap': new_allocs,
        'mod_before': ml0,
        'mod_after_poke': ml_mid,
        'mod_after_run': ml1,
        'c0': hexify_chain(c0),
        'c1': hexify_chain(c1),
    }


def H2A01():
    lab = boot('H2A01')
    c0 = chain(lab)
    lab.s.run_ms(3000)
    c1 = chain(lab)
    ok = c1['pg'] == c0['pg'] and c1['ui'] == c0['ui']
    return row('H2A01', 'PASS' if ok else 'FAIL', f"idle keep ui={hex(c1['ui'])}")


def H2A02():
    lab = boot('H2A02', open_audio=False)
    w = wrap_and_compare(lab, 'H2A02')
    lab.open_audio(64); lab.configure(64)
    c2 = chain(lab)
    ok = not w['cleared']  # no pages root before genesis maybe empty; require layout survive
    ok = w['after']['chain']['layout'] == hex(CFW_RAM_LAYOUT_EXPECTED) and c2['ui'] != 0
    dump_json('H2A02.json', {**w, 'entered': hexify_chain(c2)})
    return row('H2A02', 'PASS' if ok else 'FAIL', f"cleared={w['cleared']} entered_ui={hex(c2['ui'])}")


def H2A03():
    lab = boot('H2A03', open_audio=False)
    flows.open_menu(lab.s); lab.s.run_ms(300); flows.close_menu(lab.s)
    w = wrap_and_compare(lab, 'H2A03')
    dump_json('H2A03.json', w)
    ok = w['same_pg'] or (not w['cleared'] and w['c0']['pg'] == '0x0')
    # If pages existed, must survive
    if int(w['c0']['pg'], 16):
        ok = w['same_pg'] and not w['abandoned_core']
    return row('H2A03', 'PASS' if ok else 'FAIL', f"same_pg={w['same_pg']} aband={w['abandoned_core']}")


def H2A04():
    lab = boot('H2A04')
    w = wrap_and_compare(lab, 'H2A04')
    dump_json('H2A04.json', w)
    ok = w['same_ui'] and w['same_pg'] and not w['abandoned_core']
    return row('H2A04', 'PASS' if ok else 'FAIL',
               f"same_ui={w['same_ui']} same_pg={w['same_pg']} aband={w['abandoned_core']}")


def H2A05():
    lab = boot('H2A05')
    life.generate(lab, 'H2A05')
    w = wrap_and_compare(lab, 'H2A05')
    dump_json('H2A05.json', w)
    ok = w['same_ui'] and w['same_audio'] and not w['abandoned_core']
    return row('H2A05', 'PASS' if ok else 'FAIL',
               f"same_audio={w['same_audio']} phase={w['c1'].get('phase')} aband={w['abandoned_core']}")


def H2A06():
    lab = boot('H2A06')
    gen = life.generate(lab, 'H2A06')
    w = wrap_and_compare(lab, 'H2A06')
    dump_json('H2A06.json', {'gen': gen, **w})
    ok = w['same_ui'] and w['c1'].get('prev_valid') == 1 and w['c1'].get('phase') == 2
    return row('H2A06', 'PASS' if ok else 'FAIL',
               f"valid={w['c1'].get('prev_valid')} phase={w['c1'].get('phase')} same_ui={w['same_ui']}")


def H2A07():
    return H2A06()  # replaced below


def H2A07_preview():
    lab = boot('H2A07')
    gen = life.generate(lab, 'H2A07')
    hash0 = chain(lab)['dest_hash']
    w = wrap_and_compare(lab, 'H2A07')
    dump_json('H2A07.json', {'gen': gen, **w})
    def _as_int(x):
        if x is None: return None
        if isinstance(x, int): return x & 0xffffffff
        if isinstance(x, str): return int(x, 0) & 0xffffffff
        return int(x) & 0xffffffff
    h0, h1 = _as_int(hash0), _as_int(w['c1'].get('dest_hash'))
    ok = w['same_ui'] and w['c1'].get('prev_valid') == 1 and h0 == h1
    return row('H2A07', 'PASS' if ok else 'FAIL',
               f"hash {h0:#x}->{h1:#x} valid={w['c1'].get('prev_valid')}")


def H2A08():
    lab = boot('H2A08')
    life.generate(lab, 'H2A08')
    try:
        lab.write_step(0, note=60, velocity=80, duration=120, on=True)
    except Exception:
        pass
    lab.press(ui.BTN_BOT, after_ms=400)
    conf0 = chain(lab).get('confirm')
    w = wrap_and_compare(lab, 'H2A08')
    dump_json('H2A08.json', {'confirm0': conf0, **w})
    ok = w['same_ui']
    return row('H2A08', 'PASS' if ok else 'FAIL', f"confirm0={conf0} same_ui={w['same_ui']}")


def H2A09():
    lab = boot('H2A09')
    life.generate(lab, 'H2A09')
    lab.locate()
    lab.vp.mu.mem_write(lab.h.base + 32, bytes([7]))
    lab.press(ui.BTN_BOT, after_ms=500)
    c0 = chain(lab)
    assert c0['recovery'] == 1, c0
    steps0 = lab.read_steps(16)
    w = wrap_and_compare(lab, 'H2A09')
    c1 = chain(lab)
    # Apply should remain blocked
    lab.press(ui.BTN_BOT, after_ms=500)
    steps1 = lab.read_steps(16)
    # Leave/reentry should not bypass
    life.leave(lab, 'H2A09:leave')
    flows.close_menu(lab.s)
    lab.open_audio(64); lab.configure(64)
    c2 = chain(lab)
    dump_json('H2A09.json', {
        **w, 'after_apply_attempt_steps_changed': steps0 != steps1,
        'reentry': hexify_chain(c2),
    })
    ok = (w['same_ui'] and c1['recovery'] == 1 and c1['ui'] == c0['ui']
          and steps0 == steps1 and c2['recovery'] == 1 and c2['ui'] == c0['ui'])
    return row('H2A09', 'PASS' if ok else 'FAIL',
               f"same_ui={w['same_ui']} rec={c1.get('recovery')} reentry_rec={c2.get('recovery')} "
               f"steps_unchanged={steps0==steps1}")


def H2A10():
    lab = boot('H2A10')
    life.generate(lab, 'H2A10')
    life.leave(lab, 'H2A10:leave')
    c0 = chain(lab)
    w = wrap_and_compare(lab, 'H2A10')
    dump_json('H2A10.json', w)
    # After leave, UI may still exist as heap object owned by pages
    ok = not w['cleared'] and w['same_pg']
    return row('H2A10', 'PASS' if ok else 'FAIL', f"same_pg={w['same_pg']} cleared={w['cleared']}")


def H2A11():
    lab = boot('H2A11')
    life.generate(lab, 'H2A11')
    lab.s.run_ms(500)
    w = wrap_and_compare(lab, 'H2A11')
    dump_json('H2A11.json', w)
    ok = w['same_ui']
    return row('H2A11', 'PARTIAL' if ok else 'FAIL',
               f"same_ui={w['same_ui']} (playback not uniquely proven)")


def H2A12():
    lab = boot('H2A12')
    life.generate(lab, 'H2A12:pre')
    w = wrap_and_compare(lab, 'H2A12')
    # Same UI should still generate
    gen = life.generate(lab, 'H2A12:post')
    dump_json('H2A12.json', {**w, 'gen': gen})
    ok = w['same_ui'] and gen['audio'].get('phase_name') == 'DONE'
    return row('H2A12', 'PASS' if ok else 'FAIL',
               f"phase={gen['audio'].get('phase_name')} same_ui={w['same_ui']}")


def H2A13():
    lab = boot('H2A13')
    life.generate(lab, 'H2A13:pre')
    w = wrap_and_compare(lab, 'H2A13')
    life.generate(lab, 'H2A13:post')
    before = lab.read_steps(16)
    lab.press(ui.BTN_BOT, after_ms=700)
    after = lab.read_steps(16)
    dump_json('H2A13.json', {**w, 'changed': before != after})
    ok = w['same_ui'] and before != after
    return row('H2A13', 'PASS' if ok else 'PARTIAL', f"changed={before!=after} same_ui={w['same_ui']}")


def H2A14():
    lab = boot('H2A14')
    life.generate(lab, 'H2A14')
    cycles = []
    ui0 = chain(lab)['ui']
    audio0 = chain(lab)['audio']
    for i in range(4):
        heap0 = free_heap_stats(lab)
        w = wrap_and_compare(lab, f'H2A14:c{i}')
        heap1 = free_heap_stats(lab)
        c = chain(lab)
        cycles.append({
            'i': i,
            'same_ui': c['ui'] == ui0,
            'same_audio': c['audio'] == audio0,
            'recovery': c.get('recovery'),
            'cleared': w['cleared'],
            'abandoned_core': w['abandoned_core'],
            'free_before': heap0.get('total_free'),
            'free_after': heap1.get('total_free'),
            'largest_before': heap0.get('largest_free'),
            'largest_after': heap1.get('largest_free'),
        })
        if not (c['ui'] == ui0 and not w['cleared']):
            break
    dump_json('H2A14.json', {'ui0': hex(ui0), 'cycles': cycles})
    ok = len(cycles) == 4 and all(c['same_ui'] and not c['cleared'] and not c['abandoned_core'] for c in cycles)
    return row('H2A14', 'PASS' if ok else 'FAIL', f"cycles={cycles}")


def H2A15():
    lab = boot('H2A15')
    c0 = chain(lab)
    forward_jump(lab, 0x80000000, 2000)
    c1 = chain(lab)
    ok = c1['pg'] == c0['pg'] and c1['ui'] == c0['ui'] and c1['alive_ms'] >= 0x80000000
    dump_json('H2A15.json', {'c0': hexify_chain(c0), 'c1': hexify_chain(c1)})
    return row('H2A15', 'PASS' if ok else 'FAIL', f"alive={hex(c1['alive_ms'])}")


def H2A16():
    lab = boot('H2A16')
    c0 = chain(lab)
    # Corrupt layout word
    lab.vp.w32(CFW_RAM, 0xDEADBEEF)
    lab.s.run_ms(200)  # force check via main loop / input
    lab.s.tap(7, 50)  # back/activity
    lab.s.run_ms(200)
    c1 = chain(lab)
    dump_json('H2A16.json', {'c0': hexify_chain(c0), 'c1': hexify_chain(c1)})
    ok = c1['layout'] == CFW_RAM_LAYOUT_EXPECTED and c1['pg'] != c0['pg']
    return row('H2A16', 'PASS' if ok else 'FAIL',
               f"layout={hex(c1['layout'])} pg {hex(c0['pg'])}->{hex(c1['pg'])}")


def H2A17():
    # Synthetic short-alive retained: seed alive_ms small, millis larger — with correction must NOT clear
    lab = boot('H2A17')
    c0 = chain(lab)
    lab.vp.w32(CFW_RAM + 4, 0x100)  # alive_ms
    lab.vp.w32(FW_MILLIS, 0x2000)
    lab.s.run_ms(100)
    c1 = chain(lab)
    dump_json('H2A17.json', {'c0': hexify_chain(c0), 'c1': hexify_chain(c1)})
    ok = c1['ui'] == c0['ui'] and c1['pg'] == c0['pg']
    return row('H2A17', 'PASS' if ok else 'FAIL',
               f"same_ui={c1['ui']==c0['ui']} (short-alive must not clear under correction)")


def H2A18():
    # Synthetic long-alive retained startup model: alive high, now low without wrap seed path
    lab = boot('H2A18')
    c0 = chain(lab)
    lab.vp.w32(CFW_RAM + 4, 0xF0000000)
    lab.vp.w32(FW_MILLIS, 0x1000)
    lab.s.run_ms(100)
    c1 = chain(lab)
    dump_json('H2A18.json', {'c0': hexify_chain(c0), 'c1': hexify_chain(c1)})
    # Under correction this preserves ownership (startup wrapper is the reset path)
    ok = c1['ui'] == c0['ui'] and c1['pg'] == c0['pg']
    return row('H2A18', 'PASS' if ok else 'FAIL',
               f"same_ui={c1['ui']==c0['ui']} residual=RESET_HANDLER_BYPASS_DEFERRED")


def H2A19():
    lab = boot('H2A19')
    c = chain(lab)
    ok = c['layout'] == CFW_RAM_LAYOUT_EXPECTED and c['ui'] != 0
    dump_json('H2A19.json', hexify_chain(c))
    return row('H2A19', 'PASS' if ok else 'FAIL', f"layout={hex(c['layout'])} ui={hex(c['ui'])}")


def H2A20():
    lab = boot('H2A20')
    c0 = chain(lab)
    for _ in range(20):
        lab.s.run_ms(50)
    c1 = chain(lab)
    ok = c1['ui'] == c0['ui'] and c1['alive_ms'] >= c0['alive_ms']
    return row('H2A20', 'PASS' if ok else 'FAIL', f"alive {c0['alive_ms']}->{c1['alive_ms']}")


def main():
    env()
    assert sha256(PPF) != '', 'missing ppf'
    runners = [
        ('H2A01', H2A01), ('H2A02', H2A02), ('H2A03', H2A03), ('H2A04', H2A04),
        ('H2A05', H2A05), ('H2A06', H2A06), ('H2A07', H2A07_preview), ('H2A08', H2A08),
        ('H2A09', H2A09), ('H2A10', H2A10), ('H2A11', H2A11), ('H2A12', H2A12),
        ('H2A13', H2A13), ('H2A14', H2A14), ('H2A15', H2A15), ('H2A16', H2A16),
        ('H2A17', H2A17), ('H2A18', H2A18), ('H2A19', H2A19), ('H2A20', H2A20),
    ]
    rows = []
    for sid, fn in runners:
        print('===', sid, flush=True)
        try:
            r = fn()
            rows.append(r)
            print(sid, r['result'], r['detail'], flush=True)
        except Exception as e:
            rows.append(row(sid, 'FAIL', repr(e)))
            print(sid, 'FAIL', traceback.format_exc(), flush=True)
    tsv_write(OUT / 'ROLLOVER_REGRESSION_RESULTS.tsv', rows, ['id', 'result', 'detail'])
    dump_json('h2a_regression_summary.json', {
        'ppf': sha256(PPF),
        'snap': sha256(os.path.join(WORK, 'proto.boot.snap')),
        'rows': rows,
    })
    print('DONE', {r['id']: r['result'] for r in rows}, flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
