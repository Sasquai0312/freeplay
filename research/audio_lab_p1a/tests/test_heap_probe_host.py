#!/usr/bin/env python3
"""Host-side model of genesis_heap_probe_run (mirrors C logic). No firmware."""
import struct

GHP_WALK_MAX = 1024
GHP_NEED = 1264
HEAP_LO = 0x2003B264
HEAP_HI = 0x2005CA64


def walk(chunks, sbrk_end, walk_max=GHP_WALK_MAX):
    """chunks: list of (addr, size, next_addr|None). Returns dict like the C probe."""
    total = largest = count = 0
    end = HEAP_LO
    status = 0
    for i, (addr, sz, nxt) in enumerate(chunks):
        if i >= walk_max:
            return dict(status=2, count=count, total=total, largest=largest)
        if addr < end or addr >= HEAP_HI or (addr & 3):
            return dict(status=1, count=count, total=total, largest=largest)
        if sz < 12 or (sz & 3) or (sz & 0x80000000) or sz > (HEAP_HI - addr):
            return dict(status=1, count=count, total=total, largest=largest)
        count += 1
        total += sz
        largest = max(largest, sz)
        end = addr + sz
    if not (HEAP_LO <= sbrk_end <= HEAP_HI):
        return dict(status=1, count=count, total=total, largest=largest)
    return dict(status=0, count=count, total=total, largest=largest,
                headroom=HEAP_HI - sbrk_end, fits=int(largest >= GHP_NEED))


def main():
    # one big free chunk
    r = walk([(HEAP_LO, 54108, None)], HEAP_HI - 24)
    assert r['status'] == 0 and r['fits'] == 1 and r['count'] == 1, r
    # too small
    r = walk([(HEAP_LO, 12, None)], HEAP_HI - 24)
    assert r['fits'] == 0, r
    # signed size
    r = walk([(HEAP_LO, 0x80000000, None)], HEAP_HI - 24)
    assert r['status'] == 1, r
    # cycle / bad pointer
    r = walk([(HEAP_LO - 16, 32, None)], HEAP_HI - 24)
    assert r['status'] == 1, r
    # empty list
    r = walk([], HEAP_HI - 24)
    assert r['status'] == 0 and r['count'] == 0 and r['fits'] == 0, r
    print('test_heap_probe_host: ok')


if __name__ == '__main__':
    main()
