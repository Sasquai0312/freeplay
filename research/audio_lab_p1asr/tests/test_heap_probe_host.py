#!/usr/bin/env python3
"""Host-side model of P1A-R genesis_heap_probe_run (mirrors C logic). No firmware."""

GHP_WALK_MAX = 1024
GHP_NEED = 1264
HEAP_LO = 0x2003B264
HEAP_HI = 0x2005CA64
GHP_OK, GHP_ERR_META, GHP_ERR_LIMIT, GHP_ERR_UNSTABLE, GHP_ERR_CYCLE = 0, 1, 2, 3, 4


def walk_once(chunks, walk_max=GHP_WALK_MAX):
    total = largest = count = 0
    end = HEAP_LO
    for i, (addr, sz, nxt) in enumerate(chunks):
        if i >= walk_max:
            return GHP_ERR_LIMIT, count, total, largest
        if addr < end or addr >= HEAP_HI or (addr & 3):
            return GHP_ERR_META, count, total, largest
        if sz < 12 or (sz & 3) or (sz & 0x80000000) or sz > (HEAP_HI - addr):
            return GHP_ERR_META, count, total, largest
        count += 1
        total += sz
        largest = max(largest, sz)
        end = addr + sz
        # Host model mirrors firmware: cycles are not Floyd-detected;
        # a self-loop would eventually hit walk_max → ERR_LIMIT.
        if nxt == addr:
            return GHP_ERR_LIMIT, count, total, largest
    return GHP_OK, count, total, largest


def run(chunks, sbrk_end):
    st1, c1, t1, l1 = walk_once(chunks)
    if st1 != GHP_OK:
        return dict(status=st1)
    st2, c2, t2, l2 = walk_once(chunks)
    if st2 != GHP_OK:
        return dict(status=st2)
    if (c1, t1, l1) != (c2, t2, l2):
        return dict(status=GHP_ERR_UNSTABLE)
    if not (HEAP_LO <= sbrk_end <= HEAP_HI):
        return dict(status=GHP_ERR_META)
    return dict(status=GHP_OK, count=c1, total=t1, largest=l1,
                headroom=HEAP_HI - sbrk_end, fits=int(l1 >= GHP_NEED))


def main():
    r = run([(HEAP_LO, 54108, None)], HEAP_HI - 24)
    assert r['status'] == 0 and r['fits'] == 1 and r['count'] == 1, r
    r = run([(HEAP_LO, 12, None)], HEAP_HI - 24)
    assert r['fits'] == 0, r
    r = run([(HEAP_LO, 0x80000000, None)], HEAP_HI - 24)
    assert r['status'] == GHP_ERR_META, r
    r = run([(HEAP_LO - 16, 32, None)], HEAP_HI - 24)
    assert r['status'] == GHP_ERR_META, r
    r = run([], HEAP_HI - 24)
    assert r['status'] == 0 and r['count'] == 0 and r['fits'] == 0, r
    r = run([(HEAP_LO, 32, HEAP_LO)], HEAP_HI - 24)
    assert r['status'] == GHP_ERR_LIMIT, r
    print('test_heap_probe_host: ok')


if __name__ == '__main__':
    main()
