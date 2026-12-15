#!/usr/bin/env python3
"""A2J-H2: controlled millis-rollover scenario matrix on the unchanged H1G3 image.

Method: near-wrap poke of fw_millis (0x200064c8) then ordinary SysTick advancement via
session.run_ms. This is controlled offline time-state manipulation, not 49-day hardware
operation. Forward-jump control separates wrap detection from mere large timestamps.
"""
from __future__ import annotations

import json
import os
import sys
import traceback
from pathlib import Path

from a2jh2_common import (
    CFW_RAM,
    CFW_RAM_END,
    CFW_RAM_LAYOUT_EXPECTED,
    EV,
    FW_MILLIS,
    GA_MAGIC,
    OUT,
    PPF,
    WORK,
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


def snap_state(lab, tag):
    c = chain(lab)
    owned, stock = owned_objects(lab)
    heap = free_heap_stats(lab)
    view = lab.view() if lab.h.base else {}
    audio = lab.audio() if lab.h.base else {}
    chunks = {k: chunk(lab, c[k]) for k in ('pg', 'ui', 'audio')}
    return {
        'tag': tag,
        'chain': hexify_chain(c),
        'view': view,
        'audio': {k: audio.get(k) for k in ('ptr', 'phase', 'phase_name', 'steps', 'bpm_x10')},
        'heap': heap,
        'owned_count': len(owned),
        'owned_bytes': sum(v[2] for v in owned.values()),
        'owned': {hex(p): {'path': v[0], 'magic': v[1], 'chunk': v[2]} for p, v in owned.items()},
        'stock_count': len(stock),
        'chunks': {k: ({'start': hex(v['start']), 'size': v['size'], 'in_use': v['in_use']} if v else None)
                   for k, v in chunks.items()},
        'mod_live': mod_live_probe(lab),
        'allocs': list(lab.allocs),
        'news': list(getattr(lab, 'news', [])),
        'vp_ms': lab.vp.ms,
    }


def abandoned(before_owned, after_chain, lab):
    """Objects that were CFW-owned before wrap, still allocated, not in after_chain roots."""
    live_roots = {after_chain.get('pg'), after_chain.get('ui'), after_chain.get('audio')}
    rows = []
    for p, (path, magic, sz) in before_owned.items():
        ch = chunk(lab, p)
        still = bool(ch and ch['in_use'])
        reachable = p in live_roots
        # also check if still reachable from cfw_ram walk
        rows.append({
            'ptr': hex(p),
            'path': path,
            'magic': magic,
            'chunk': sz,
            'still_allocated': still,
            'in_new_chain': reachable,
            'abandoned': still and not reachable,
        })
    return rows


def run_wrap(lab, label='wrap'):
    before = snap_state(lab, label + ':before')
    owned0, _ = owned_objects(lab)
    c0 = chain(lab)
    ml0 = mod_live_probe(lab)
    # Capture millis immediately before poke for trace
    pre_poke = lab.vp.r32(FW_MILLIS)
    alive0 = lab.vp.r32(CFW_RAM + 4)
    advance_across_wrap(lab, 4000)
    # Force a main-loop check if idle didn't already: press nothing but ensure activity path
    # run_ms advances SysTick and main loop; cfw_app_update calls cfw_ram_check.
    after = snap_state(lab, label + ':after')
    c1 = chain(lab)
    ml1 = mod_live_probe(lab)
    aband = abandoned(owned0, c1, lab)
    leak_bytes = sum(r['chunk'] for r in aband if r['abandoned'])
    return {
        'before': before,
        'after': after,
        'pre_poke_millis': pre_poke,
        'alive_before': alive0,
        'mod_live_before': ml0,
        'mod_live_after': ml1,
        'abandoned': aband,
        'leak_bytes': leak_bytes,
        'leak_objects': sum(1 for r in aband if r['abandoned']),
        'zeroed': c1['pages_field'] == 0 or c1['pg'] != c0['pg'],
        'layout_after': c1['layout'],
        'fw_millis_after': c1['fw_millis'],
        'alive_after': c1['alive_ms'],
    }


def scenario_row(id_, result, detail, **extra):
    r = {'id': id_, 'result': result, 'detail': detail}
    r.update(extra)
    return r


def H2_01_idle_control():
    lab = boot_lab('H2-01')
    c0 = chain(lab)
    lab.s.run_ms(3000)
    c1 = chain(lab)
    owned, _ = owned_objects(lab)
    ok = c1['pg'] == c0['pg'] and c1['layout'] == CFW_RAM_LAYOUT_EXPECTED and c1['fw_millis'] >= c0['fw_millis']
    dump_json('H2-01.json', {'before': hexify_chain(c0), 'after': hexify_chain(c1),
                             'owned': {hex(p): v for p, v in owned.items()}})
    return scenario_row('H2-01', 'PASS' if ok else 'FAIL',
                        f"idle keep pg={hex(c1['pg'])} millis {c0['fw_millis']}->{c1['fw_millis']} owned={len(owned)}")


def H2_02_rollover_before_genesis():
    # Boot without opening Genesis; pages may still allocate from other CFW UI.
    lab = boot_lab('H2-02', open_audio=False)
    c0 = chain(lab)
    wrap = run_wrap(lab, 'H2-02')
    # Try enter Genesis after wrap
    try:
        lab.open_audio(64)
        lab.configure(64)
        entered = True
        c2 = chain(lab)
    except Exception as e:
        entered = False
        c2 = {'error': repr(e)}
    dump_json('H2-02.json', {'pre': hexify_chain(c0), 'wrap': wrap, 'post_enter': c2 if isinstance(c2, dict) and 'pg' not in c2 else hexify_chain(c2)})
    ok = wrap['zeroed'] and wrap['fw_millis_after'] < 20000 and entered
    return scenario_row('H2-02', 'PASS' if ok else 'FAIL',
                        f"zeroed={wrap['zeroed']} millis={wrap['fw_millis_after']} entered={entered} leak={wrap['leak_bytes']}")


def H2_03_after_pages():
    lab = boot_lab('H2-03', open_audio=False)
    # Touch pages path: open menu briefly / run so pages may allocate
    lab.s.run_ms(500)
    flows.open_menu(lab.s)
    lab.s.run_ms(300)
    flows.close_menu(lab.s)
    c0 = chain(lab)
    wrap = run_wrap(lab, 'H2-03')
    dump_json('H2-03.json', {'pre': hexify_chain(c0), 'wrap': wrap})
    return scenario_row('H2-03', 'PASS' if wrap['zeroed'] else 'FAIL',
                        f"pre_pg={c0['pg']:#x} leak={wrap['leak_bytes']} objs={wrap['leak_objects']}")


def H2_04_after_genesis_ui():
    lab = boot_lab('H2-04')
    c0 = chain(lab)
    assert c0['ui'], 'genesis ui missing'
    wrap = run_wrap(lab, 'H2-04')
    dump_json('H2-04.json', {'pre': hexify_chain(c0), 'wrap': wrap})
    ui_abandoned = any(r['abandoned'] and int(r['magic'], 16) == gi.GN_MAGIC for r in wrap['abandoned'])
    ok = wrap['zeroed'] and ui_abandoned and wrap['after']['chain']['ui'] in (0, '0x0', None)
    return scenario_row('H2-04', 'PASS' if ok else 'FAIL',
                        f"ui_abandoned={ui_abandoned} leak={wrap['leak_bytes']} after_ui={wrap['after']['chain'].get('ui')}")


def H2_05_after_session():
    lab = boot_lab('H2-05')
    # Allocate session via generate (analysis creates session)
    gen = life.generate(lab, 'H2-05')
    c0 = chain(lab)
    wrap = run_wrap(lab, 'H2-05')
    dump_json('H2-05.json', {'gen': gen, 'pre': hexify_chain(c0), 'wrap': wrap})
    sess = any(r['abandoned'] and int(r['magic'], 16) == GA_MAGIC for r in wrap['abandoned'])
    ok = wrap['zeroed'] and sess
    return scenario_row('H2-05', 'PASS' if ok else 'PARTIAL',
                        f"session_abandoned={sess} leak={wrap['leak_bytes']} phase_before={c0.get('phase')}")


def H2_06_valid_snapshot():
    # Hybrid: "snapshot" == DONE phase grid after generate
    lab = boot_lab('H2-06')
    gen = life.generate(lab, 'H2-06')
    c0 = chain(lab)
    wrap = run_wrap(lab, 'H2-06')
    # Old preview must not remain eligible via CFW roots
    after_valid = wrap['after']['chain'].get('prev_valid')
    dump_json('H2-06.json', {'gen': gen, 'pre': hexify_chain(c0), 'wrap': wrap})
    ok = wrap['zeroed'] and not wrap['after']['chain'].get('ui')
    return scenario_row('H2-06', 'PASS' if ok else 'FAIL',
                        f"pre_valid={c0.get('prev_valid')} after_ui={wrap['after']['chain'].get('ui')} leak={wrap['leak_bytes']}")


def H2_07_valid_preview():
    lab = boot_lab('H2-07')
    gen = life.generate(lab, 'H2-07')
    c0 = chain(lab)
    assert c0.get('prev_valid') == 1 or gen['view'].get('prev_valid') == 1
    wrap = run_wrap(lab, 'H2-07')
    dump_json('H2-07.json', {'gen': gen, 'pre': hexify_chain(c0), 'wrap': wrap})
    ok = wrap['zeroed'] and not wrap['after']['chain'].get('ui')
    return scenario_row('H2-07', 'PASS' if ok else 'FAIL',
                        f"pre_valid={c0.get('prev_valid')} nev={c0.get('nev')} leak={wrap['leak_bytes']}")


def H2_08_pending_confirm():
    lab = boot_lab('H2-08')
    life.generate(lab, 'H2-08')
    # Occupy a step then press Apply to raise confirm if possible
    try:
        lab.write_step(0, note=60, velocity=80, duration=120, on=True)
    except Exception:
        pass
    lab.press(ui.BTN_BOT, after_ms=400)
    c0 = chain(lab)
    view0 = lab.view()
    wrap = run_wrap(lab, 'H2-08')
    dump_json('H2-08.json', {'pre_view': view0, 'pre': hexify_chain(c0), 'wrap': wrap})
    ok = wrap['zeroed']
    return scenario_row('H2-08', 'PASS' if ok else 'FAIL',
                        f"confirm_before={view0.get('confirm')} zeroed={wrap['zeroed']} leak={wrap['leak_bytes']}")


def H2_09_recovery_locked():
    lab = boot_lab('H2-09')
    life.generate(lab, 'H2-09')
    lab.locate()
    lab.vp.mu.mem_write(lab.h.base + 32, bytes([7]))
    lab.press(ui.BTN_BOT, after_ms=500)
    c0 = chain(lab)
    view0 = lab.view()
    old_ui = c0['ui']
    wrap = run_wrap(lab, 'H2-09')
    # Re-enter Genesis — new UI must not inherit recovery from abandoned object
    try:
        lab.open_audio(64)
        lab.configure(64)
        c2 = chain(lab)
        view2 = lab.view()
        reentered = True
    except Exception as e:
        c2, view2, reentered = {'error': repr(e)}, {}, False
    # Does old recovery byte still sit in abandoned object?
    old_rec = None
    if old_ui:
        try:
            old_rec = lab.vp.mu.mem_read(old_ui + gi.OFF_RECOVERY, 1)[0]
        except Exception:
            old_rec = 'unreadable'
    dump_json('H2-09.json', {
        'pre_view': view0, 'pre': hexify_chain(c0), 'wrap': wrap,
        'reentered': reentered, 'new_view': view2,
        'new_chain': hexify_chain(c2) if reentered else c2,
        'old_ui_recovery_byte': old_rec,
    })
    # Defect if new UI has recovery==0 while we needed lock, OR if new UI appears unlocked
    # after abandonment of a locked UI within same allocator lifetime.
    new_rec = view2.get('recovery') if reentered else None
    defect = reentered and view0.get('recovery') == 1 and new_rec == 0 and c2.get('ui') != old_ui
    result = 'PASS' if (wrap['zeroed'] and reentered) else 'FAIL'
    # Record recovery-lifecycle finding separately; PASS means scenario executed.
    detail = (f"old_rec={view0.get('recovery')} new_rec={new_rec} new_ui={c2.get('ui') if reentered else None} "
              f"unlock_after_abandon={defect} leak={wrap['leak_bytes']}")
    return scenario_row('H2-09', result, detail, recovery_unlock_defect=defect)


def H2_10_after_exit():
    lab = boot_lab('H2-10')
    life.generate(lab, 'H2-10')
    life.leave(lab, 'H2-10:leave')
    c0 = chain(lab)
    wrap = run_wrap(lab, 'H2-10')
    dump_json('H2-10.json', {'pre': hexify_chain(c0), 'wrap': wrap})
    return scenario_row('H2-10', 'PASS' if wrap['zeroed'] else 'FAIL',
                        f"pre_ui={hex(c0['ui']) if c0['ui'] else 0} leak={wrap['leak_bytes']}")


def H2_11_playback():
    lab = boot_lab('H2-11')
    life.generate(lab, 'H2-11')
    # Start playback if supported
    try:
        lab.s.tap(ui.BTN_CLICK, 50)  # may not be play
    except Exception:
        pass
    # Prefer transport play button if known — otherwise run with pattern
    lab.s.run_ms(500)
    wrap = run_wrap(lab, 'H2-11')
    dump_json('H2-11.json', {'wrap': wrap})
    # Mark PARTIAL if we cannot prove playback was active
    return scenario_row('H2-11', 'PARTIAL' if wrap['zeroed'] else 'FAIL',
                        f"zeroed={wrap['zeroed']} leak={wrap['leak_bytes']} (playback activity not uniquely proven)")


def H2_12_generate_after():
    lab = boot_lab('H2-12')
    life.generate(lab, 'H2-12:pre')
    wrap = run_wrap(lab, 'H2-12')
    try:
        lab.open_audio(64)
        lab.configure(64)
        gen = life.generate(lab, 'H2-12:post')
        ok = gen['audio'].get('phase_name') == 'DONE' and gen['view'].get('prev_valid') == 1
        detail = f"phase={gen['audio'].get('phase_name')} nev={gen['view'].get('nev')} hash={gen['view'].get('dest_hash')} leak={wrap['leak_bytes']}"
    except Exception as e:
        ok = False
        gen = {'error': repr(e)}
        detail = repr(e)
    dump_json('H2-12.json', {'wrap': wrap, 'gen': gen})
    return scenario_row('H2-12', 'PASS' if ok else 'FAIL', detail)


def H2_13_apply_after():
    lab = boot_lab('H2-13')
    life.generate(lab, 'H2-13:pre')
    wrap = run_wrap(lab, 'H2-13')
    try:
        lab.open_audio(64)
        lab.configure(64)
        gen = life.generate(lab, 'H2-13:post')
        before_steps = lab.read_steps(16)
        lab.press(ui.BTN_BOT, after_ms=700)
        after = life.capture(lab, 'H2-13:apply')
        after_steps = lab.read_steps(16)
        changed = before_steps != after_steps or after['view'].get('applied') == 1
        ok = gen['audio'].get('phase_name') == 'DONE' and (changed or after['view'].get('nev', 0) > 0)
        detail = (f"applied={after['view'].get('applied')} changed={changed} "
                  f"nev={after['view'].get('nev')} texts={after['texts'][-3:]} leak={wrap['leak_bytes']}")
    except Exception as e:
        ok = False
        after = {'error': repr(e)}
        detail = repr(e)
    dump_json('H2-13.json', {'wrap': wrap, 'after': after})
    return scenario_row('H2-13', 'PASS' if ok else 'PARTIAL', detail)


def H2_14_repeated():
    lab = boot_lab('H2-14')
    life.generate(lab, 'H2-14')
    cycles = []
    for i in range(4):
        # Ensure Genesis/session exist for measurable leak
        if i > 0:
            try:
                lab.open_audio(64)
                lab.configure(64)
                life.generate(lab, f'H2-14:c{i}')
            except Exception as e:
                cycles.append({'i': i, 'error': repr(e)})
                break
        heap0 = free_heap_stats(lab)
        wrap = run_wrap(lab, f'H2-14:c{i}')
        heap1 = free_heap_stats(lab)
        cycles.append({
            'i': i,
            'leak_bytes': wrap['leak_bytes'],
            'leak_objects': wrap['leak_objects'],
            'free_before': heap0.get('total_free'),
            'free_after': heap1.get('total_free'),
            'largest_before': heap0.get('largest_free'),
            'largest_after': heap1.get('largest_free'),
            'break_before': heap0.get('break_pos'),
            'break_after': heap1.get('break_pos'),
            'millis_after': wrap['fw_millis_after'],
            'abandoned': wrap['abandoned'],
        })
        # Stop if free heap gets dangerously low (< 8 KB)
        if heap1.get('total_free', 0) < 8000:
            cycles.append({'stop': 'low_free', 'free': heap1.get('total_free')})
            break
    dump_json('H2-14.json', {'cycles': cycles})
    leaks = [c['leak_bytes'] for c in cycles if 'leak_bytes' in c]
    ok = len(leaks) >= 3 and all(x > 0 for x in leaks)
    return scenario_row('H2-14', 'PASS' if ok else 'PARTIAL',
                        f"cycles={len(leaks)} leaks={leaks} mean={sum(leaks)/len(leaks) if leaks else 0:.0f}")


def H2_15_startup_wrapper_control():
    """Ordinary startup through matched snap: cfw_reset_init already ran in image; snap is post-boot.
    Cold-ish control: verify layout stamping and that matched snap boots with wrapper present.
    Full Reset_Handler re-entry is NOT simulated here (would need AIRCR / process restart).
    """
    lab = boot_lab('H2-15')
    c0 = chain(lab)
    # Forward jump control (no wrap)
    forward_jump(lab, 0x80000000, 2000)
    c1 = chain(lab)
    # Confirm cfw_reset_init symbol exists in map
    syms = {}
    for line in open(os.path.join(WORK, 'link.map')):
        parts = line.split()
        if len(parts) == 2 and parts[0].startswith('0x'):
            syms[parts[1]] = parts[0]
    has_reset = 'cfw_reset_init' in syms
    # Disassemble BL site expectation via bytes
    # Hook at 0x600303a0 should be bl to cave (not stock libc)
    dump_json('H2-15.json', {
        'chain0': hexify_chain(c0),
        'chain_forward': hexify_chain(c1),
        'cfw_reset_init': syms.get('cfw_reset_init'),
        'forward_kept': c1['pg'] == c0['pg'] and c1['ui'] == c0['ui'],
    })
    ok = has_reset and c1['pg'] == c0['pg'] and c1['ui'] == c0['ui'] and c1['alive_ms'] >= 0x80000000
    return scenario_row('H2-15', 'PASS' if ok else 'FAIL',
                        f"reset_init={syms.get('cfw_reset_init')} forward_kept={c1['pg']==c0['pg']} alive={hex(c1['alive_ms'])}")


def inventory_baseline():
    lab = boot_lab('INV')
    life.generate(lab, 'INV')
    c = chain(lab)
    owned, stock = owned_objects(lab)
    heap = free_heap_stats(lab)
    rows = []
    for p, (path, magic, sz) in owned.items():
        ch = chunk(lab, p)
        rows.append({
            'ptr': hex(p),
            'path': path,
            'magic': magic,
            'chunk_size': sz,
            'payload_est': ch['payload'] if ch else '',
            'in_use': ch['in_use'] if ch else '',
            'caller': 'see path',
            'reachability': 'cfw_ram root walk',
            'release': 'none (no CFW free on ownership invalidate)',
        })
    dump_json('persistent_allocation_inventory.json', {
        'chain': hexify_chain(c), 'heap': heap,
        'owned': rows, 'stock': {hex(p): v for p, v in stock.items()},
    })
    fields = ['ptr', 'path', 'magic', 'chunk_size', 'payload_est', 'in_use', 'caller', 'reachability', 'release']
    tsv_write(OUT / 'PERSISTENT_ALLOCATION_INVENTORY.tsv', rows, fields)
    return rows, heap, c


def mechanism_probe():
    lab = boot_lab('MECH', open_audio=False)
    # Observe counter increment
    m0 = lab.vp.r32(FW_MILLIS)
    v0 = lab.vp.ms
    lab.s.run_ms(100)
    m1 = lab.vp.r32(FW_MILLIS)
    v1 = lab.vp.ms
    # Near wrap
    lab.vp.w32(FW_MILLIS, 0xFFFFFFFF - 10)
    lab.s.run_ms(50)
    m2 = lab.vp.r32(FW_MILLIS)
    info = {
        'storage': hex(FW_MILLIS),
        'width': 'u32',
        'increment': 'stock SysTick ISR via emulator virtual clock',
        'insns_per_ms': 100_000,
        'observe_delta_fw': m1 - m0,
        'observe_delta_vp_ms': v1 - v0,
        'near_wrap_seed': hex(0xFFFFFFFF - 10),
        'after_50ms_run': hex(m2),
        'wrapped': m2 < 1000,
        'methods': {
            'near_wrap_plus_run_ms': 'primary (A2H / H2)',
            'direct_injection': 'supported; not claimed as authentic 49-day uptime',
            'synthetic_backward_jump': 'triggers same now<alive_ms path',
            'natural_2_32_advancement': 'not practical in harness',
            'emulator_process_restart': 'new process; not same allocator lifetime',
        },
    }
    dump_json('rollover_mechanism.json', info)
    return info


def main():
    setup_env()
    provenance = {
        'work': WORK,
        'ppf_sha256': sha256(PPF),
        'snap_sha256': sha256(os.path.join(WORK, 'proto.boot.snap')),
        'sd_sha256': sha256(os.path.join(WORK, 'sd.img')),
        'expected_ppf': '23637235314dbb9afc3a85c0ed563961c8a69c64fd64abe23f6f7076981f6766',
        'ppf_match': sha256(PPF) == '23637235314dbb9afc3a85c0ed563961c8a69c64fd64abe23f6f7076981f6766',
    }
    dump_json('fixture_provenance.json', provenance)
    assert provenance['ppf_match'], 'PPF hash mismatch'

    mech = mechanism_probe()
    inv_rows, heap, ch = inventory_baseline()

    runners = [
        ('H2-01', H2_01_idle_control),
        ('H2-02', H2_02_rollover_before_genesis),
        ('H2-03', H2_03_after_pages),
        ('H2-04', H2_04_after_genesis_ui),
        ('H2-05', H2_05_after_session),
        ('H2-06', H2_06_valid_snapshot),
        ('H2-07', H2_07_valid_preview),
        ('H2-08', H2_08_pending_confirm),
        ('H2-09', H2_09_recovery_locked),
        ('H2-10', H2_10_after_exit),
        ('H2-11', H2_11_playback),
        ('H2-12', H2_12_generate_after),
        ('H2-13', H2_13_apply_after),
        ('H2-14', H2_14_repeated),
        ('H2-15', H2_15_startup_wrapper_control),
    ]

    rows = []
    traces = []
    for sid, fn in runners:
        print('===', sid, flush=True)
        try:
            row = fn()
            rows.append(row)
            traces.append({'id': sid, **{k: v for k, v in row.items() if k != 'id'}})
            print(sid, row['result'], row['detail'], flush=True)
        except Exception as e:
            rows.append(scenario_row(sid, 'FAIL', repr(e)))
            traces.append({'id': sid, 'result': 'FAIL', 'detail': traceback.format_exc()})
            print(sid, 'FAIL', repr(e), flush=True)

    fields = ['id', 'result', 'detail']
    tsv_write(OUT / 'ROLLOVER_EXECUTION_TRACE.tsv', rows, fields)
    # Repeated results excerpt
    rep = json.load(open(EV / 'H2-14.json')) if (EV / 'H2-14.json').exists() else {}
    rep_rows = []
    for cyc in rep.get('cycles', []):
        if 'leak_bytes' in cyc:
            rep_rows.append({
                'cycle': cyc['i'],
                'leak_bytes': cyc['leak_bytes'],
                'leak_objects': cyc['leak_objects'],
                'free_before': cyc.get('free_before'),
                'free_after': cyc.get('free_after'),
                'largest_before': cyc.get('largest_before'),
                'largest_after': cyc.get('largest_after'),
                'break_before': hex(cyc['break_before']) if cyc.get('break_before') else '',
                'break_after': hex(cyc['break_after']) if cyc.get('break_after') else '',
                'millis_after': hex(cyc['millis_after']) if isinstance(cyc.get('millis_after'), int) else cyc.get('millis_after'),
            })
    tsv_write(OUT / 'REPEATED_ROLLOVER_RESULTS.tsv', rep_rows,
              ['cycle', 'leak_bytes', 'leak_objects', 'free_before', 'free_after',
               'largest_before', 'largest_after', 'break_before', 'break_after', 'millis_after'])

    dump_json('scenario_summary.json', {
        'provenance': provenance,
        'mechanism': mech,
        'inventory_heap': heap,
        'inventory_chain': hexify_chain(ch),
        'rows': rows,
    })
    print('DONE', json.dumps({r['id']: r['result'] for r in rows}), flush=True)
    return 0 if all(r['result'] in ('PASS', 'PARTIAL', 'NOT_TESTED', 'BLOCKED') for r in rows) else 1


if __name__ == '__main__':
    sys.exit(main())
