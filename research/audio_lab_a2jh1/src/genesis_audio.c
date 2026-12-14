/* A2J-H1 prototype. A fixed path is read, checked, closed, then stored.
 * GA_DONE is not set if the read, the trailing-byte check, the structure, or the close fails. */
#include "genesis_audio.h"
#include "slice.h"
#include <stddef.h>

#define RHYTHM_POS 80u

#ifdef CFW_MOD

extern void *fw_malloc_r(void *reent, u32 size);
extern void *fw_impure_ptr;
extern u32 *fw_malloc_free_list;
extern char fw_heap_lo[], fw_heap_hi[];
extern int a2jh1_read_rhythm(u8 *vel, u16 *bpm_x10, u8 *steps, u8 *sens);

void *memset(void *s, int c, size_t n)
{
    unsigned char *p = s;
    while (n--)
        *p++ = (unsigned char)c;
    return s;
}

int genesis_heap_fits(u32 n)
{
    u32 req = ((n + 3u) & ~3u) + 8u, guard = 0, sz;
    const char *end = fw_heap_lo, *p;
    const u32 *c = fw_malloc_free_list;
    while (c) {
        p = (const char *)c;
        if (guard++ >= 1024u || p < end || p >= fw_heap_hi || ((u32)p & 3u))
            return 0;
        sz = c[0];
        if (sz < 12u || (sz & 3u) || sz > (u32)(fw_heap_hi - p))
            return 0;
        if (sz >= req)
            return 1;
        end = p + sz;
        c = (const u32 *)c[1];
    }
    return 0;
}

struct genesis_audio *genesis_audio_get(void **slot)
{
    struct genesis_audio *a = *slot;
    if (a && a->magic == GA_MAGIC)
        return a;
    if (!genesis_heap_fits(sizeof *a))
        return 0;
    a = fw_malloc_r(fw_impure_ptr, sizeof *a);
    if (!a)
        return 0;
    memset(a, 0, sizeof *a);
    a->magic = GA_MAGIC;
    *slot = a;
    return a;
}

void genesis_audio_retire(struct genesis_audio *a)
{
    u32 i;
    if (!a || a->magic != GA_MAGIC)
        return;
    a->phase = GA_CANCELLED;
    a->steps = 0;
    a->pad = 0;
    a->bpm_x10 = 0;
    a->pos = 0;
    a->limit = 0;
    for (i = 0; i < GA_STEPS; i++)
        a->vel[i] = 0;
}

int genesis_audio_source_matches(const struct genesis_audio *a, void *ctx)
{
    (void)ctx;
    return a && a->magic == GA_MAGIC && a->phase == GA_DONE;
}

int genesis_audio_tempo_ok(const struct genesis_audio *a, float bpm)
{
    u16 tenths;
    if (!a || a->magic != GA_MAGIC || a->phase != GA_DONE)
        return 0;
    if (!(bpm >= 20.0f && bpm <= 400.0f))
        return 0;
    tenths = (u16)(bpm * 10.0f + 0.5f);
    return tenths == a->bpm_x10;
}

int genesis_audio_load(struct genesis_audio *a, u32 steps, u32 bpm_x10, u32 sens_pct)
{
    u8 vel[GA_STEPS];
    u16 got_bpm = 0;
    u8 got_steps = 0, got_sens = 0;
    u32 i;
    if (!a || a->magic != GA_MAGIC)
        return GA_ERR_READ;
    genesis_audio_retire(a);
    if (steps < 1 || steps > GA_STEPS || bpm_x10 < 200 || bpm_x10 > 4000 || sens_pct > 100)
        return a->phase;
    if (!a2jh1_read_rhythm(vel, &got_bpm, &got_steps, &got_sens))
        return a->phase;
    if (got_steps != steps || got_bpm != bpm_x10 || got_sens != sens_pct) {
        a->phase = GA_ERR_CHANGED;
        return a->phase;
    }
    for (i = 0; i < GA_STEPS; i++)
        a->vel[i] = vel[i];
    a->steps = got_steps;
    a->pad = got_sens;
    a->bpm_x10 = got_bpm;
    a->src = 0;
    a->pos = RHYTHM_POS;
    a->limit = RHYTHM_POS;
    a->phase = GA_DONE;
    return a->phase;
}

int genesis_audio_begin(struct genesis_audio *a, void *ctx, u32 src, u32 steps, float bpm, float sens)
{
    u32 tenths, pct;
    (void)ctx;
    (void)src;
    if (!(bpm >= 20.0f && bpm <= 400.0f) || !(sens >= 0.0f && sens <= 1.0f)) {
        if (a && a->magic == GA_MAGIC)
            genesis_audio_retire(a);
        return GA_ERR_READ;
    }
    tenths = (u32)(bpm * 10.0f + 0.5f);
    pct = (u32)(sens * 100.0f + 0.5f);
    return genesis_audio_load(a, steps, tenths, pct);
}

int genesis_audio_step(struct genesis_audio *a, void *ctx, u32 max_chunks)
{
    (void)ctx;
    (void)max_chunks;
    if (a && a->phase == GA_RUN)
        a->phase = GA_ERR_READ;
    return a ? a->phase : GA_ERR_READ;
}

void genesis_audio_cancel(struct genesis_audio *a)
{
    if (a && a->phase == GA_RUN)
        a->phase = GA_CANCELLED;
}

u32 genesis_audio_event_word(const struct genesis_audio *a, u32 index, u32 packed, u32 gate)
{
    u32 i, n = 0;
    u8 root, vmin, vmax, v;
    if (!a || a->phase != GA_DONE || gate < 1 || gate > 960)
        return 0;
    root = (u8)packed;
    vmin = (u8)(packed >> 8);
    vmax = (u8)(packed >> 16);
    for (i = 0; i < a->steps && i < GA_STEPS; i++) {
        if (!a->vel[i])
            continue;
        if (n == index) {
            v = a->vel[i];
            if (v < vmin)
                v = vmin;
            if (v > vmax)
                v = vmax;
            return 0x80000000u | ((u32)i << 16) | ((u32)v << 8) | root;
        }
        n++;
    }
    return 0;
}

#endif
