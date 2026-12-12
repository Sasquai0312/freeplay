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

void genesis_heap_probe_run(genesis_heap_probe *out)
{
    u32 guard = 0, sz, total = 0, largest = 0, count = 0;
    const char *end = fw_heap_lo, *p;
    const u32 *c;
    u32 sbrk_end, headroom = 0;
    u32 status = GHP_OK;

    out->magic = GHP_MAGIC;
    out->count = 0;
    out->total = 0;
    out->largest = 0;
    out->sbrk_end = 0;
    out->headroom = 0;
    out->fits_need = 0;
    out->status = GHP_ERR_META;

    c = fw_malloc_free_list;
    while (c) {
        p = (const char *)c;
        if (guard++ >= GHP_WALK_MAX) {
            status = GHP_ERR_LIMIT;
            goto done;
        }
        if (p < end || p >= fw_heap_hi || ((u32)p & 3u)) {
            status = GHP_ERR_META;
            goto done;
        }
        sz = c[0];
        /* Signed-size agreement with _malloc_r: refuse size that would look
         * negative as a signed 32-bit quantity, and refuse non-multiples of 4. */
        if (sz < 12u || (sz & 3u) || (sz & 0x80000000u) || sz > (u32)(fw_heap_hi - p)) {
            status = GHP_ERR_META;
            goto done;
        }
        count++;
        total += sz;
        if (sz > largest)
            largest = sz;
        end = p + sz;
        c = (const u32 *)c[1];
    }

    sbrk_end = *SBRK_END_ADDR;
    if (!((u32)fw_heap_lo <= sbrk_end && sbrk_end <= (u32)fw_heap_hi)) {
        status = GHP_ERR_META;
        goto done;
    }
    headroom = (u32)fw_heap_hi - sbrk_end;
    out->sbrk_end = sbrk_end;
    out->headroom = headroom;
    out->count = count;
    out->total = total;
    out->largest = largest;
    out->fits_need = largest >= GHP_NEED ? 1u : 0u;
    out->status = GHP_OK;
    return;

done:
    out->status = status;
}

u32 genesis_heap_probe_format(const genesis_heap_probe *p, char *dst, u32 cap, u32 which)
{
    char *out = dst, *end;
    if (!dst || cap < 2)
        return 0;
    end = dst + cap - 1;
    if (!p || p->magic != GHP_MAGIC || p->status != GHP_OK) {
        const char *m = "heap ?";
        while (*m && out < end)
            *out++ = *m++;
        *out = 0;
        return (u32)(out - dst);
    }
    /* Single toast, ≤32 chars: H n# f# L# s# Y|N */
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
