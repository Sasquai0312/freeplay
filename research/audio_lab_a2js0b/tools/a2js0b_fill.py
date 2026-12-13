#!/usr/bin/env python3
"""Watch 0x804d900c through one import so the fill's store PCs are recorded."""
import collections
import json
import os
import sys

from unicorn import UC_HOOK_MEM_WRITE

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'cfw', 'vdev'), os.path.join(ROOT, 'cfw', 'tests')]
os.environ.setdefault('VPLAY_DIR', '/tmp/a2js0b-vplay')

SPAN = 0x804D900C
N = 8192


def main():
    import flows
    from vdev_slice import Device
    d = Device('/tmp/freeplay-g6d/PlayPlus_v1.3.0.ppf', '/tmp/a2js0b-vplay/stock.boot.snap')
    s, vp = d.s, d.vp
    pcs = collections.Counter()
    host = collections.Counter()
    orig = vp.mu.mem_write

    def host_write(addr, data):
        data = bytes(data)
        if addr < SPAN + N and addr + len(data) > SPAN:
            host[(addr, len(data))] += 1
        return orig(addr, data)

    vp.mu.mem_write = host_write

    def on_write(mu, access, addr, size, value, _):
        pcs[(vp.pc(), size, 'audio' if getattr(vp, '_in_audio', False) else vp.ipsr)] += 1

    vp.mu.hook_add(UC_HOOK_MEM_WRITE, on_write, begin=SPAN, end=SPAN + N - 1)
    s.run_ms(80)
    flows.load_samples(s, [0], settle_ms=2000)
    flows.close_menu(s)
    top = [{'pc': hex(pc), 'size': sz, 'ipsr': ipsr, 'n': n} for (pc, sz, ipsr), n in pcs.most_common(20)]
    host_rows = [{'addr': hex(a), 'n': n, 'count': c} for (a, n), c in host.most_common(12)]
    out = dict(span=hex(SPAN), nbytes=N, groups=len(pcs), writes=sum(pcs.values()), top=top,
               host_writes=sum(host.values()), host_bytes=sum(a[1] * c for a, c in host.items()),
               host_top=host_rows)
    json.dump(out, open('/tmp/a2js0b-run/fill.json', 'w'), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
