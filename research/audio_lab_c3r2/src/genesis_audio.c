/* C3-R2 measurement variant of the A2I session. The baseline build does not use this file.
 * A zero volatile guard fail-closes every subtracted candidate before a PCM load,
 * a file call, a preview, or Apply. The bytes after the guard are what the link measures. */
#include "genesis_audio.h"
#include "slice.h"
#include "c3r2_mode.h"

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

#ifndef GA_NO_PRECHECK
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
#endif

#if defined(C3R2_R2) || defined(C3R2_R3) || defined(C3R2_READER)
static int c3r2_closed(void)
{
    volatile u32 hold = 0;
    return hold == 0;
}
#endif

#if defined(C3R2_READER)
extern int c3r2_open(u8 *fil, u8 *scratch, u32 scratch_n, u32 *rate, u16 *channels, u32 *data_bytes);
extern int c3r2_pull(u8 *fil, u8 *dst, u32 dst_n, u32 *data_bytes, u16 channels, u32 *frames_out);
extern void c3r2_close(u8 *fil);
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

#if !defined(C3R2_R3)
static int same_source(const struct genesis_audio *a, void *ctx)
{
    struct sample s;
    return cfw_sample_get(ctx, a->src, &s) && s.ch[0] == a->ch0 && s.ch[1] == a->ch1 &&
           s.channels == a->channels && s.frames == a->frames;
}
#endif

int genesis_audio_source_matches(const struct genesis_audio *a, void *ctx)
{
    if (!a || a->magic != GA_MAGIC)
        return 0;
#if defined(C3R2_R3)
    (void)ctx;
    return 1;
#else
    return same_source(a, ctx);
#endif
}

static void fold_onsets(struct genesis_audio *a, u32 got)
{
    u32 i;
    for (i = 0; i < got; i++) {
        u32 k = (u32)((float)a->ev[i].onset_frame / a->step_frames + 0.5f);
        if (k < a->steps && !a->vel[k])
            a->vel[k] = a->ev[i].velocity ? a->ev[i].velocity : 1;
    }
}

int genesis_audio_begin(struct genesis_audio *a, void *ctx, u32 src, u32 steps, float bpm, float sens)
{
    alr_config c;
    float lim;
#if defined(C3R2_R2) || defined(C3R2_R3) || defined(C3R2_READER)
    if (c3r2_closed()) {
        a->phase = GA_ERR_READ;
        return a->phase;
    }
#endif
    a->phase = GA_ERR_READ;
    if (!(bpm >= 20.0f && bpm <= 400.0f) || steps < 1 || steps > GA_STEPS)
        return a->phase;
#if defined(C3R2_READER)
    {
        u32 rate = 0, nbytes = 0;
        u16 ch = 0;
        (void)ctx;
        (void)src;
        if (!c3r2_open(a->fil, (u8 *)a->buf, sizeof a->buf, &rate, &ch, &nbytes))
            return a->phase;
        a->src = 0;
        a->ch0 = 0;
        a->ch1 = 0;
        a->channels = ch;
        a->frames = rate;
        a->pos = 0;
        a->limit = nbytes;
        a->steps = (u8)steps;
        a->step_frames = (float)rate * 15.0f / bpm;
        lim = a->step_frames * (float)steps;
        if ((float)(nbytes / ((u32)ch * 2u)) < lim)
            a->limit = nbytes;
        memset(a->vel, 0, sizeof a->vel);
        alr_config_defaults(&c, rate, ch);
        c.sensitivity = sens;
        a->phase = alr_init(&a->st, &c) == ALR_OK ? GA_RUN : GA_ERR_ENGINE;
        if (a->phase != GA_RUN)
            c3r2_close(a->fil);
        return a->phase;
    }
#else
    {
        struct sample s;
        if (!cfw_sample_get(ctx, src, &s) || !(s.rate >= 8000.0f && s.rate <= 192000.0f))
            return a->phase;
        a->src = (u8)src;
#if defined(C3R2_R2)
        a->ch0 = 0;
        a->ch1 = 0;
#else
        a->ch0 = s.ch[0];
        a->ch1 = s.ch[1];
#endif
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
#endif
}

int genesis_audio_step(struct genesis_audio *a, void *ctx, u32 max_chunks)
{
#if defined(C3R2_R2) || defined(C3R2_R3) || defined(C3R2_READER)
    if (c3r2_closed()) {
        if (a->phase == GA_RUN)
            a->phase = GA_ERR_READ;
        return a->phase;
    }
#endif
#if defined(C3R2_READER)
    (void)ctx;
    while (a->phase == GA_RUN && max_chunks--) {
        u32 frames = 0, got = 0;
        int r;
        if (!a->limit) {
            c3r2_close(a->fil);
            a->phase = GA_DONE;
            break;
        }
        if (!c3r2_pull(a->fil, (u8 *)a->buf, sizeof a->buf, &a->limit, (u16)a->channels, &frames)) {
            a->phase = GA_ERR_READ;
            break;
        }
        r = alr_process(&a->st, a->buf, frames, a->ev, GA_EV, &got);
        if (r != ALR_OK) {
            c3r2_close(a->fil);
            a->phase = GA_ERR_ENGINE;
            break;
        }
        fold_onsets(a, got);
        a->pos += frames;
    }
    return a->phase;
#else
    while (a->phase == GA_RUN && max_chunks--) {
        u32 n = a->limit - a->pos, got = 0, i;
        const s16 *in;
        int r;
        if (!n) {
            a->phase = GA_DONE;
            break;
        }
#if !defined(C3R2_R3)
        if (!same_source(a, ctx)) {
            a->phase = GA_ERR_CHANGED;
            break;
        }
#else
        (void)ctx;
#endif
        if (n > GA_CHUNK)
            n = GA_CHUNK;
#if defined(C3R2_R2)
        memset(a->buf, 0, sizeof a->buf);
        in = a->buf;
        (void)i;
#else
        in = a->ch0 + a->pos;
        if (a->channels == 2) {
            for (i = 0; i < n; i++) {
                a->buf[2 * i] = a->ch0[a->pos + i];
                a->buf[2 * i + 1] = a->ch1[a->pos + i];
            }
            in = a->buf;
        }
#endif
        r = alr_process(&a->st, in, n, a->ev, GA_EV, &got);
        if (r != ALR_OK) {
            a->phase = GA_ERR_ENGINE;
            break;
        }
        fold_onsets(a, got);
        a->pos += n;
    }
    return a->phase;
#endif
}

void genesis_audio_cancel(struct genesis_audio *a)
{
    if (a->phase == GA_RUN)
        a->phase = GA_CANCELLED;
#if defined(C3R2_READER)
    if (!c3r2_closed())
        c3r2_close(a->fil);
#endif
}

#endif
