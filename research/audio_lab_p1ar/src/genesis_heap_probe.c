#include "genesis_heap_probe.h"

/* Stock v1.3.0 addresses (A2F/A2G/A2H). Verified against symbols.ld / _sbrk. */
extern u32 *fw_malloc_free_list;
extern char fw_heap_lo[], fw_heap_hi[];

#define SBRK_END_ADDR ((volatile u32 *)0x2003b198u)

static void put_dec(char **pp, char *end, u32 v)
{
    char tmp[10];
    int n = 0;
    char *p = *pp;
    if (p >= end)
        return;
    if (v == 0) {
        if (p < end)
            *p++ = '0';
        *pp = p;
        return;
    }
    while (v && n < 10) {
        tmp[n++] = (char)('0' + (v % 10u));
        v /= 10u;
    }
    while (n-- && p < end)
        *p++ = tmp[n];
    *pp = p;
}

/* Single fail-closed walk. Writes only through out_* locals; never mutates heap. */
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
        /* Signed-size agreement with _malloc_r. */
        if (sz < 12u || (sz & 3u) || (sz & 0x80000000u) || sz > (u32)(fw_heap_hi - p))
            return GHP_ERR_META;
        count++;
        total += sz;
        if (sz > largest)
            largest = sz;
        end = p + sz;
        c = (const u32 *)c[1];

        /* Floyd cycle detection without auxiliary storage. */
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

    sbrk_end = *SBRK_END_ADDR;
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

u32 genesis_heap_probe_format(const genesis_heap_probe *p, char *dst, u32 cap, u32 which)
{
    char *out = dst, *end;
    if (!dst || cap < 2)
        return 0;
    end = dst + cap - 1;
    if (!p || p->magic != GHP_MAGIC || p->status != GHP_OK) {
        const char *m = "heap ?";
        if (p && p->magic == GHP_MAGIC) {
            if (p->status == GHP_ERR_UNSTABLE)
                m = "heap unstable";
            else if (p->status == GHP_ERR_CYCLE)
                m = "heap cycle";
            else if (p->status == GHP_ERR_LIMIT)
                m = "heap limit";
            else
                m = "heap bad";
        }
        while (*m && out < end)
            *out++ = *m++;
        *out = 0;
        return (u32)(out - dst);
    }
    (void)which;
    *out++ = 'H';
    *out++ = ' ';
    *out++ = 'n';
    put_dec(&out, end, p->count);
    if (out < end)
        *out++ = ' ';
    *out++ = 'f';
    put_dec(&out, end, p->total);
    if (out < end)
        *out++ = ' ';
    *out++ = 'L';
    put_dec(&out, end, p->largest);
    if (out < end)
        *out++ = ' ';
    *out++ = 's';
    put_dec(&out, end, p->headroom);
    if (out < end)
        *out++ = ' ';
    if (out < end)
        *out++ = (p->fits_need ? 'Y' : 'N');
    *out = 0;
    return (u32)(out - dst);
}
