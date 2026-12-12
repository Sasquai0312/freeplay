"""A2H §15: model a warm reset after long uptime. RAM outside the stock .data/.bss ranges keeps its
content, so the cfw_ram header (layout, alive_ms) from the previous boot is pre-seeded; fw_millis is
pre-seeded too and must be cleared by the stock startup. Records the first write to each word and the
header once the main loop has run.
usage: warm_reset_model.py PPF RUN_MS(virtual) LAYOUT_HEX ALIVE_HEX"""
import sys
import os
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../cfw/vdev')]
import boot
from unicorn import UC_HOOK_MEM_WRITE
from unicorn import arm_const as A
vp = boot.make(sys.argv[1])
CFW, MILLIS = 0x20002700, 0x200064c8
layout, alive = int(sys.argv[3], 16), int(sys.argv[4], 16)
vp.mu.mem_write(CFW, layout.to_bytes(4, 'little') + alive.to_bytes(4, 'little'))
vp.mu.mem_write(CFW + 0x100 - 4, (0xDEADBEEF).to_bytes(4, 'little'))
vp.mu.mem_write(MILLIS, (alive + 0x1234).to_bytes(4, 'little'))
first = {}


def w(mu, acc, addr, size, val, _):
    k = 'cfw_ram.layout' if addr < CFW + 4 else 'cfw_ram.alive_ms' if addr < CFW + 8 else 'cfw_ram.tail' \
        if addr < MILLIS else 'fw_millis'
    first.setdefault(k, (hex(mu.reg_read(A.UC_ARM_REG_PC)), hex(addr), hex(val), 'vp.ms=%d' % vp.ms))


vp.mu.hook_add(UC_HOOK_MEM_WRITE, w, begin=CFW, end=CFW + 7)
vp.mu.hook_add(UC_HOOK_MEM_WRITE, w, begin=CFW + 0xfc, end=CFW + 0xff)
vp.mu.hook_add(UC_HOOK_MEM_WRITE, w, begin=MILLIS, end=MILLIS + 3)
t = int(sys.argv[2])
vp.run(10 ** 11, on_chunk=lambda v: setattr(v, 'stopped', '_ok') if v.ms >= t else None)
print('ran to vp.ms', vp.ms, 'stopped', vp.stopped)
print('seeded layout', hex(layout), 'alive_ms', hex(alive), 'fw_millis', hex(alive + 0x1234))
print('first writes (pc, addr, value):', first)
print('after: layout', hex(vp.r32(CFW)), 'alive_ms', hex(vp.r32(CFW + 4)), 'tail', hex(vp.r32(CFW + 0xfc)),
      'fw_millis', hex(vp.r32(MILLIS)))
