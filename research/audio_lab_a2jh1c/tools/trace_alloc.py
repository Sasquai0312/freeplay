#!/usr/bin/env python3
"""Trace the stock operator-new failure path. No allocator patch.

The 592-byte null return is injected at fw_malloc_r entry. That is not heap exhaustion.
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [
    os.path.join(ROOT, 'cfw', 'vdev'),
    os.path.join(ROOT, 'cfw', 'tests'),
    os.path.join(ROOT, 'research', 'g5c_2', 'diagnostics'),
    os.path.join(ROOT, 'research', 'audio_lab_a2jh1b', 'tools'),
]
os.environ.setdefault('VPLAY_DIR', '/tmp/a2jh1b-vplay')

from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_SP  # noqa: E402
import g5c2_interact as gi  # noqa: E402
from vplay import ISR_RET  # noqa: E402

PPF = sys.argv[1]
SNAP = '/tmp/a2jh1b-vplay/proto.boot.snap'
NEW = 0x600AAB64
NEW_BODY = 0x600AD664
MALLOC = 0x60150BF4
OPEN = 0x600AA8D0
OPEN_AFTER = 0x600AA8E6
NULL_RETURN = 0x600AD672
FAIL_CALL = 0x600AC580
AFTER_LOOP = 0x600AC544
SPIN = 0x600AD6A0
FLAG = 0x20004C94
OUT = os.path.join(os.path.dirname(__file__), '..', 'evidence', 'operator_new_trace.json')


def main():
    h = gi.H(PPF, SNAP)
    vp = h.vp
    mu = vp.mu
    flag = mu.mem_read(FLAG, 1)[0]
    slot = int.from_bytes(mu.mem_read(FLAG + 4, 4), 'little')
    seen = {'malloc': 0, 'null_epilogue': 0, 'fail_call': 0, 'after_loop': 0,
            'spin': 0, 'open_after': 0, 'injected': 0}
    pcs = []

    def note(addr):
        if len(pcs) < 32 or addr in (SPIN, OPEN_AFTER, NULL_RETURN, AFTER_LOOP):
            pcs.append(addr)

    def on_malloc(v):
        sz = v.mu.reg_read(UC_ARM_REG_R1) & 0xFFFFFFFF
        seen['malloc'] += 1
        if sz == 0x250:
            seen['injected'] += 1
            v.mu.reg_write(UC_ARM_REG_R0, 0)
            v.mu.reg_write(UC_ARM_REG_PC, v.mu.reg_read(UC_ARM_REG_LR))

    def hit(key):
        def fn(v):
            seen[key] += 1
            note(v.pc() & ~1)
            if key == 'spin' and seen['spin'] == 1:
                v.mu.emu_stop()
        return fn

    vp.hook_addr(MALLOC, on_malloc)
    vp.hook_addr(NULL_RETURN, hit('null_epilogue'))
    vp.hook_addr(FAIL_CALL, hit('fail_call'))
    vp.hook_addr(AFTER_LOOP, hit('after_loop'))
    vp.hook_addr(SPIN, hit('spin'))
    vp.hook_addr(OPEN_AFTER, hit('open_after'))

    sp = mu.reg_read(UC_ARM_REG_SP) & 0xFFFFFFFF
    wrapper = (sp - 0x300) & ~7
    path = wrapper + 0x80
    mu.mem_write(wrapper, b'\x00' * 0x70)
    mu.mem_write(path, b'/AudioLab/source.gar\x00')
    mu.reg_write(UC_ARM_REG_SP, wrapper - 0x40)
    mu.reg_write(UC_ARM_REG_R0, wrapper)
    mu.reg_write(UC_ARM_REG_R1, path)
    mu.reg_write(UC_ARM_REG_R2, 1)
    mu.reg_write(UC_ARM_REG_LR, ISR_RET | 1)
    before = vp.stopped
    mu.emu_start(OPEN | 1, ISR_RET, count=50_000_000)
    at_spin = (vp.pc() & ~1) == SPIN
    # Eight more instructions, still on the branch-to-self, with no emulator stop reason.
    vp.stopped = None
    mu.emu_start((vp.pc() & ~1) | 1, ISR_RET, count=8)
    after_pcs = []
    # The start above already ran them. Re-read is the end PC. Step one at a time for the list.
    # Re-execute is unnecessary: emu_start count=8 leaves PC on the same instruction.
    end_pc = vp.pc() & ~1
    row = {
        'class': 'controlled fw_file_open with injected fw_malloc_r null for 592 bytes',
        'oom_flag': flag,
        'word_after_flag': hex(slot),
        'seen': seen,
        'pcs_head': [hex(p) for p in pcs[:40]],
        'pc_at_instruction_budget': hex(SPIN) if at_spin else hex(vp.pc() & ~1),
        'pc_after_eight_more_from_that_pc': hex(end_pc),
        'note': 'Frozen emu_start does not advance DWT_CYCCNT. A budget that ends before the poll returns has not executed the self-branch.',
        'open_continued': seen['open_after'] > 0,
        'returned_to_sentinel': (end_pc == ISR_RET),
        'emulator_stop_before': before,
        'emulator_stop_after': vp.stopped,
        'wrapper_fil': hex(int.from_bytes(mu.mem_read(wrapper + 0x68, 4), 'little')),
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w') as f:
        json.dump(row, f, indent=2)
    print(json.dumps(row, indent=2))


if __name__ == '__main__':
    main()
