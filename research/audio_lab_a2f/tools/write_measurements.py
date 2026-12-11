#!/usr/bin/env python3
"""Collect the A2F machine-readable measurements into results/a2f_measurements.json."""
import json
import os
import re

R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'results')


def jload(*p):
    return json.load(open(os.path.join(R, *p)))


def count(path):
    t = open(os.path.join(R, path)).read()
    return dict(passed=len(re.findall(r'^PASS', t, re.M)), failed=len(re.findall(r'^FAIL', t, re.M)))


def main():
    configs = jload('configs.json')
    s1 = jload('s1_arm_results.json')
    sess = jload('ga_session_results.json')
    r1 = jload('r1_a2e_harness_s1', 'a2e_vdev_results.json')
    r2 = jload('r2_audio_lab_vdev', 'a2f_audio_lab_vdev.json')
    isr = jload('isr_alloc_reach.json')
    emu = {f[:-4]: count(os.path.join('genesis_emu', f)) for f in sorted(os.listdir(os.path.join(R, 'genesis_emu')))
           if f.endswith('.log') and not f.endswith('_boot.log')}
    out = dict(
        phase='A2F',
        extension_window=65536, reserve=2048,
        configs={k: {x: v[x] for x in ('config', 'codegen', 'ext', 'free', 'budget', 'cave', 'ext_sha256',
                                       'delta_vs_F0_plain')} for k, v in configs.items()},
        builds={
            'F1m': dict(ext=60840, verify='PASS', emu_slice='43/43'),
            'F1int': dict(ext=59704, verify='FAIL (tbb table at 0x601959e6 could not be sized)', emu_slice='43/43',
                          accepted=False),
            'F6m': dict(ext=63228, verify='PASS', emu_slice='43/43', ppf_sha256=r2['ppf_sha256']),
        },
        savings=dict(s1_engine=212, c1_on_g6d=436, c1_on_complete_feature=668, total_non_overlapping=880,
                     c2_rejected_additional_on_f6=780),
        s1=dict(host_cases=3125, host_identity_checks=1277934, host_mismatches=0,
                arm=s1),
        session_arm=dict(passed=sum(1 for x in sess['results'] if x['ok']), total=len(sess['results']),
                         sizeof_genesis_audio=sess['sizeof'], heap_chunk=1264, chunk_sweep=sess['profile']),
        r1_a2e_experiment_s1_harness=dict(passed=r1['passed'], total=r1['total'], harness_size=r1['harness_size'],
                                          step_insns_4x256=51891, a2e_reference_step_insns=55065),
        r2_audio_lab_ui=dict(passed=r2['passed'], total=r2['total'], ppf_sha256=r2['ppf_sha256'],
                             pacing_note=r2.get('pacing_note')),
        isr_allocator_reachability={k: isr[k] for k in ('vtor', 'handlers', 'instructions_walked',
                                                        'allocator_reached_directly', 'resolved_indirect',
                                                        'unresolved_indirect', 'unresolved_by_kind')},
        genesis_emulator_suites=emu,
        ram=dict(cfw_ram_delta=0, data_bss=0, genesis_ui_bytes=[3208, 3212], session_bytes=1256, stack_bytes=232),
    )
    json.dump(out, open(os.path.join(R, 'a2f_measurements.json'), 'w'), indent=1)
    print(json.dumps({k: out[k] for k in ('savings', 'genesis_emulator_suites')}, indent=1))


if __name__ == '__main__':
    main()
