/* A2J-H0 measurement body. Acquisition and the rhythm engine are not called.
 * Begin never stores GA_DONE, so the preview loop and Apply do not receive analysis. */
#include "genesis_audio.h"
#include "slice.h"
#include "a2jh0_mode.h"
#include <stddef.h>

#ifdef CFW_MOD

extern void *fw_malloc_r(void *reent, u32 size);
extern void *fw_impure_ptr;
extern u32 *fw_malloc_free_list;
extern char fw_heap_lo[], fw_heap_hi[];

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

int genesis_audio_source_matches(const struct genesis_audio *a, void *ctx)
{
    (void)ctx;
    return a && a->magic == GA_MAGIC;
}

#if defined(A2JH0_RHYTHM)
extern int a2jh0_load_rhythm(u8 *vel, u16 *bpm_x10, u8 *steps, u8 *sens);
#elif defined(A2JH0_EVENTS)
extern int a2jh0_load_events(u8 *marker);
#endif

int genesis_audio_begin(struct genesis_audio *a, void *ctx, u32 src, u32 steps, float bpm, float sens)
{
    (void)ctx;
    (void)src;
    (void)steps;
    (void)bpm;
    (void)sens;
    a->phase = GA_ERR_READ;
#if defined(A2JH0_RHYTHM)
    {
        u16 bpm_x10 = 0;
        u8 rec_steps = 0, rec_sens = 0;
        if (a2jh0_load_rhythm(a->vel, &bpm_x10, &rec_steps, &rec_sens)) {
            a->steps = rec_steps;
            a->pad = rec_sens;
            a->step_frames = (float)bpm_x10 / 10.0f;
        }
    }
#elif defined(A2JH0_EVENTS)
    {
        u8 marker = 0;
        if (a2jh0_load_events(&marker))
            a->pad = marker;
    }
#endif
    a->phase = GA_ERR_READ;
    return a->phase;
}

int genesis_audio_step(struct genesis_audio *a, void *ctx, u32 max_chunks)
{
    (void)ctx;
    (void)max_chunks;
    if (a->phase == GA_RUN)
        a->phase = GA_ERR_READ;
    return a->phase;
}

void genesis_audio_cancel(struct genesis_audio *a)
{
    if (a->phase == GA_RUN)
        a->phase = GA_CANCELLED;
}

#endif
