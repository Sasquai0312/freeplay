#include "genesis_heap_probe.h"

extern u32 *fw_malloc_free_list;
extern char fw_heap_lo[], fw_heap_hi[];
/* Absolute symbol at the _sbrk end word (symbols.ld fw_sbrk_end). */
extern u32 fw_sbrk_end;

static u32 walk_once(u32 *count_o, u32 *total_o, u32 *largest_o)
{
    u32 guard = 0, sz, total = 0, largest = 0, count = 0;
    const char *end = fw_heap_lo, *p;
    const u32 *c, *tort, *hare;

    c = fw_malloc_free_list;
    tort = c;
    hare = c;
    while (c) {
        p = (const char *)c;
        if (guard++ >= GHP_WALK_MAX)
            return GHP_ERR_LIMIT;
        if (p < end || p >= fw_heap_hi || ((u32)p & 3u))
            return GHP_ERR_META;
        sz = c[0];
        if (sz < 12u || (sz & 3u) || (sz & 0x80000000u) || sz > (u32)(fw_heap_hi - p))
            return GHP_ERR_META;
        count++;
        total += sz;
        if (sz > largest)
            largest = sz;
        end = p + sz;
        c = (const u32 *)c[1];

        if (hare) {
            hare = (const u32 *)hare[1];
            if (hare) {
                if ((const char *)hare < fw_heap_lo || (const char *)hare >= fw_heap_hi
                    || ((u32)hare & 3u))
                    return GHP_ERR_META;
                hare = (const u32 *)hare[1];
            }
            if (guard & 1u) {
                if (tort)
                    tort = (const u32 *)tort[1];
            }
            if (hare && tort && hare == tort)
                return GHP_ERR_CYCLE;
        }
    }

    *count_o = count;
    *total_o = total;
    *largest_o = largest;
    return GHP_OK;
}

void genesis_heap_probe_run(genesis_heap_probe *out)
{
    u32 c1, t1, l1, c2, t2, l2, st, sbrk_end, headroom;

    out->magic = GHP_MAGIC;
    out->count = 0;
    out->total = 0;
    out->largest = 0;
    out->sbrk_end = 0;
    out->headroom = 0;
    out->fits_need = 0;
    out->status = GHP_ERR_META;

    st = walk_once(&c1, &t1, &l1);
    if (st != GHP_OK) {
        out->status = st;
        return;
    }
    st = walk_once(&c2, &t2, &l2);
    if (st != GHP_OK) {
        out->status = st;
        return;
    }
    if (c1 != c2 || t1 != t2 || l1 != l2) {
        out->status = GHP_ERR_UNSTABLE;
        return;
    }

    sbrk_end = fw_sbrk_end;
    if (!((u32)fw_heap_lo <= sbrk_end && sbrk_end <= (u32)fw_heap_hi)) {
        out->status = GHP_ERR_META;
        return;
    }
    headroom = (u32)fw_heap_hi - sbrk_end;
    out->sbrk_end = sbrk_end;
    out->headroom = headroom;
    out->count = c1;
    out->total = t1;
    out->largest = l1;
    out->fits_need = l1 >= GHP_NEED ? 1u : 0u;
    out->status = GHP_OK;
}
