#!/usr/bin/env python3
"""Same injected 592-byte null, with the emulator clock running.

vp.run advances DWT_CYCCNT and delivers SysTick. The frozen emu_start trace does not.
The null return is injected at fw_malloc_r. It is not heap exhaustion.
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [
    os.path.join(ROOT, 'cfw', 'vdev'),
    os.path.join(ROOT, 'cfw', 'tests'),
    os.path.join(ROOT, 'research', 'g5c_2', 'diagnostics'),
]
os.environ.setdefault('VPLAY_DIR', '/tmp/a2jh1b-vplay')

from unicorn.arm_const import (  # noqa: E402
    UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R4,
    UC_ARM_REG_SP,
)
import g5c2_interact as gi  # noqa: E402
from vplay import ISR_RET  # noqa: E402

PPF = sys.argv[1]
SNAP = '/tmp/a2jh1b-vplay/proto.boot.snap'
MALLOC = 0x60150BF4
OPEN = 0x600AA8D0
OPEN_AFTER = 0x600AA8E6
SPIN = 0x600AD6A0
LOOP = 0x600AFDFA
POLL_RETURN = 0x600AFE08
FLAG = 0x20004C94
PAST_WAIT0 = 0x600AFD98
PAST_WAIT1 = 0x600AFDCA
STATE2_CLEAR = 0x600AFDB0
OUT = os.path.join(os.path.dirname(__file__), '..', 'evidence', 'operator_new_clocked.json')


def main():
    h = gi.H(PPF, SNAP)
    vp = h.vp
    mu = vp.mu
    flag = mu.mem_read(FLAG, 1)[0]
    seen = {'injected': 0, 'open_after': 0, 'spin': 0, 'loop': 0,
            'past_wait0': 0, 'past_wait1': 0, 'state2_clear': 0, 'poll_return': 0}
    stages = []
    poll_exit = {}

    def on_malloc(v):
        sz = v.mu.reg_read(UC_ARM_REG_R1) & 0xFFFFFFFF
        if sz == 0x250:
            seen['injected'] += 1
            v.mu.reg_write(UC_ARM_REG_R0, 0)
            v.mu.reg_write(UC_ARM_REG_PC, v.mu.reg_read(UC_ARM_REG_LR))

    def on_loop(v):
        seen['loop'] += 1
        if seen['loop'] == 1 or seen['loop'] % 5000 == 0:
            r4 = v.mu.reg_read(UC_ARM_REG_R4) & 0xFFFFFFFF
            stages.append({
                'n': seen['loop'],
                'obj': hex(r4),
                'b0': v.mu.mem_read(r4, 1)[0],
                'b8': v.mu.mem_read(r4 + 8, 1)[0],
                'ms': getattr(v, 'ms', 0),
            })

    def bump(key):
        def fn(v):
            seen[key] += 1
        return fn

    def on_poll_return(v):
        seen['poll_return'] += 1
        r4 = v.mu.reg_read(UC_ARM_REG_R4) & 0xFFFFFFFF
        poll_exit['obj'] = hex(r4)
        poll_exit['b0'] = v.mu.mem_read(r4, 1)[0]
        poll_exit['b8'] = v.mu.mem_read(r4 + 8, 1)[0]
        sp = v.mu.reg_read(UC_ARM_REG_SP) & 0xFFFFFFFF
        stacked = int.from_bytes(v.mu.mem_read(sp + 4, 4), 'little') & ~1
        poll_exit['stacked_return'] = hex(stacked)
        poll_exit['lr_register'] = hex(v.mu.reg_read(UC_ARM_REG_LR) & ~1)

    def on_spin(v):
        seen['spin'] += 1
        if seen['spin'] == 1:
            v.stopped = 'trace stop: branch-to-self reached'
            v.mu.emu_stop()

    def on_open_after(v):
        seen['open_after'] += 1
        v.stopped = 'trace stop: fw_file_open continued'
        v.mu.emu_stop()

    vp.hook_addr(MALLOC, on_malloc)
    vp.hook_addr(LOOP, on_loop)
    vp.hook_addr(PAST_WAIT0, bump('past_wait0'))
    vp.hook_addr(PAST_WAIT1, bump('past_wait1'))
    vp.hook_addr(STATE2_CLEAR, bump('state2_clear'))
    vp.hook_addr(POLL_RETURN, on_poll_return)
    vp.hook_addr(SPIN, on_spin)
    vp.hook_addr(OPEN_AFTER, on_open_after)

    wrapper = 0x20070000
    path = 0x20070100
    mu.mem_write(wrapper, b'\x00' * 0x80)
    mu.mem_write(path, b'/AudioLab/source.gar\x00')
    mu.reg_write(UC_ARM_REG_R0, wrapper)
    mu.reg_write(UC_ARM_REG_R1, path)
    mu.reg_write(UC_ARM_REG_R2, 1)
    mu.reg_write(UC_ARM_REG_LR, ISR_RET | 1)
    mu.reg_write(UC_ARM_REG_PC, OPEN | 1)
    ran = vp.run(25_000_000)
    end = vp.pc() & ~1
    # If the self-branch was reached, eight more instructions stay on it.
    spin_before_extra = seen['spin']
    stayed = None
    if end == SPIN and vp.stopped and str(vp.stopped).startswith('trace stop'):
        vp.stopped = None
        vp.mu.emu_start(end | 1, 0xFFFFFFFF, count=8)
        stayed = (vp.pc() & ~1) == SPIN
        vp.stopped = 'trace stop: branch-to-self reached'
    row = {
        'class': 'controlled fw_file_open, injected 592-byte null, emulator clock running',
        'oom_flag': flag,
        'instructions': ran,
        'seen': seen,
        'stages': stages,
        'poll_exit': poll_exit,
        'spin_hits_before_extra': spin_before_extra,
        'spin_hits_after_eight': seen['spin'],
        'pc': hex(end),
        'open_continued': seen['open_after'] > 0,
        'self_branch_stayed_for_eight': stayed,
        'stopped': vp.stopped,
        'wrapper_fil': hex(int.from_bytes(mu.mem_read(wrapper + 0x68, 4), 'little')),
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w') as f:
        json.dump(row, f, indent=2)
    print(json.dumps(row, indent=2))


if __name__ == '__main__':
    main()
