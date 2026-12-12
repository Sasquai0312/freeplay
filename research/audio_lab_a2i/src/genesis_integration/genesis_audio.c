/* Genesis Audio lab session (see genesis_audio.h). */
#include "genesis_audio.h"
#include "slice.h"

#ifdef CFW_MOD

/* newlib-nano _malloc_r(reent, size): NULL and errno = ENOMEM on failure. Unlike operator new it has
 * no fatal out-of-memory path (research/audio_lab_a2g/SAFE_ALLOCATION_STRATEGY_COMPARISON.md). */
extern void *fw_malloc_r(void *reent, u32 size);
extern void *fw_impure_ptr; /* newlib _impure_ptr: the reent block errno lives in */
/* newlib-nano state (stock image, research/audio_lab_a2f/ALLOCATION_SAFETY_REPORT.md). */
extern u32 *fw_malloc_free_list;
extern char fw_heap_lo[], fw_heap_hi[];

void *memset(void *s, int c, size_t n)
{
    unsigned char *p = s;
    while (n--)
        *p++ = (unsigned char)c;
    return s;
}

#ifndef GA_NO_PRECHECK /* F5 measurement build only */
int genesis_heap_fits(u32 n)
{
    u32 req = ((n + 3u) & ~3u) + 8u, guard = 0, sz;
    const char *end = fw_heap_lo, *p;
    const u32 *c = fw_malloc_free_list;
    /* _free_r keeps the list address-ordered without overlaps, inside the sbrk arena; anything else
     * refuses. Sizes are bounded by the arena, so _malloc_r's signed size test agrees with this one. */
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
#endif

struct genesis_audio *genesis_audio_get(void **slot)
{
    struct genesis_audio *a = *slot;
    if (a && a->magic == GA_MAGIC)
        return a;
#ifndef GA_NO_PRECHECK
    if (!genesis_heap_fits(sizeof *a))
        return 0;
#endif
    a = fw_malloc_r(fw_impure_ptr, sizeof *a);
    if (!a)
        return 0;
    memset(a, 0, sizeof *a);
    a->magic = GA_MAGIC;
    *slot = a;
    return a;
}

static int same_source(const struct genesis_audio *a, void *ctx)
{
    struct sample s;
    return cfw_sample_get(ctx, a->src, &s) && s.ch[0] == a->ch0 && s.ch[1] == a->ch1 &&
           s.channels == a->channels && s.frames == a->frames;
}

int genesis_audio_source_matches(const struct genesis_audio *a, void *ctx)
{
    return a && a->magic == GA_MAGIC && same_source(a, ctx);
}

int genesis_audio_begin(struct genesis_audio *a, void *ctx, u32 src, u32 steps, float bpm, float sens)
{
    struct sample s;
    alr_config c;
    float lim;
    a->phase = GA_ERR_READ;
    if (!cfw_sample_get(ctx, src, &s) || !(s.rate >= 8000.0f && s.rate <= 192000.0f) ||
        !(bpm >= 20.0f && bpm <= 400.0f) || steps < 1 || steps > GA_STEPS)
        return a->phase;
    a->src = (u8)src;
    a->ch0 = s.ch[0];
    a->ch1 = s.ch[1];
    a->channels = s.channels;
    a->frames = s.frames;
    a->pos = 0;
    a->steps = (u8)steps;
    a->step_frames = s.rate * 15.0f / bpm;
    lim = a->step_frames * (float)steps;
    a->limit = lim < (float)s.frames ? (u32)lim : s.frames;
    memset(a->vel, 0, sizeof a->vel);
    alr_config_defaults(&c, (u32)s.rate, (u16)s.channels);
    c.sensitivity = sens;
    a->phase = alr_init(&a->st, &c) == ALR_OK ? GA_RUN : GA_ERR_ENGINE;
    return a->phase;
}

int genesis_audio_step(struct genesis_audio *a, void *ctx, u32 max_chunks)
{
    while (a->phase == GA_RUN && max_chunks--) {
        u32 n = a->limit - a->pos, got = 0, i;
        const s16 *in;
        int r;
        if (!n) {
            a->phase = GA_DONE;
            break;
        }
        if (!same_source(a, ctx)) {
            a->phase = GA_ERR_CHANGED;
            break;
        }
        if (n > GA_CHUNK)
            n = GA_CHUNK;
        in = a->ch0 + a->pos;
        if (a->channels == 2) {
            for (i = 0; i < n; i++) {
                a->buf[2 * i] = a->ch0[a->pos + i];
                a->buf[2 * i + 1] = a->ch1[a->pos + i];
            }
            in = a->buf;
        }
        r = alr_process(&a->st, in, n, a->ev, GA_EV, &got);
        if (r != ALR_OK) {
            a->phase = GA_ERR_ENGINE;
            break;
        }
        for (i = 0; i < got; i++) {
            u32 k = (u32)((float)a->ev[i].onset_frame / a->step_frames + 0.5f);
            if (k < a->steps && !a->vel[k])
                a->vel[k] = a->ev[i].velocity ? a->ev[i].velocity : 1;
        }
        a->pos += n;
    }
    return a->phase;
}

void genesis_audio_cancel(struct genesis_audio *a)
{
    if (a->phase == GA_RUN)
        a->phase = GA_CANCELLED;
}

#endif
