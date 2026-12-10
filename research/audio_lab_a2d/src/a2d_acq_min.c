/* Minimal Route-A-shaped sequential reader for linked-size experiments.
 * Caller provides PCM pointers — does not touch firmware. No .bss/.data. */
#include "a2d_freestanding.h"

typedef struct a2d_sample_view {
    const int16_t *ch0;
    const int16_t *ch1;
    uint32_t channels;
    uint32_t frames;
    uint32_t rate;
    uint32_t start;
    uint32_t end; /* exclusive; 0 => frames */
} a2d_sample_view;

typedef struct a2d_reader {
    a2d_sample_view view;
    uint32_t pos;
    uint32_t generation;
    uint32_t expect_generation;
    volatile int cancel;
} a2d_reader;

enum { A2D_ACQ_OK = 0, A2D_ACQ_PARAM = -1, A2D_ACQ_CANCEL = -2, A2D_ACQ_STALE = -3 };

int a2d_reader_init(a2d_reader *r, const a2d_sample_view *v)
{
    uint32_t end;
    if (!r || !v || !v->ch0 || v->channels < 1 || v->channels > 2 || !v->frames || v->rate < 8000)
        return A2D_ACQ_PARAM;
    if (v->channels > 1 && !v->ch1)
        return A2D_ACQ_PARAM;
    end = v->end ? v->end : v->frames;
    if (v->start >= end || end > v->frames)
        return A2D_ACQ_PARAM;
    a2d_memset(r, 0, sizeof(*r));
    r->view = *v;
    r->expect_generation = 0;
    return A2D_ACQ_OK;
}

void a2d_reader_cancel(a2d_reader *r)
{
    if (r)
        r->cancel = 1;
}

void a2d_reader_set_generation(a2d_reader *r, uint32_t g)
{
    if (r)
        r->generation = g;
}

int a2d_reader_read(a2d_reader *r, int16_t *interleaved, uint32_t *nframes)
{
    uint32_t end, avail, want, i, c;
    if (!r || !interleaved || !nframes)
        return A2D_ACQ_PARAM;
    if (r->cancel)
        return A2D_ACQ_CANCEL;
    if (r->generation != r->expect_generation)
        return A2D_ACQ_STALE;
    end = r->view.end ? r->view.end : r->view.frames;
    if (r->view.start + r->pos >= end) {
        *nframes = 0;
        return A2D_ACQ_OK;
    }
    avail = end - (r->view.start + r->pos);
    want = *nframes;
    if (want > avail)
        want = avail;
    for (i = 0; i < want; i++) {
        uint32_t f = r->view.start + r->pos + i;
        interleaved[i * r->view.channels] = r->view.ch0[f];
        if (r->view.channels > 1)
            interleaved[i * r->view.channels + 1] = r->view.ch1[f];
        (void)c;
    }
    r->pos += want;
    *nframes = want;
    return A2D_ACQ_OK;
}

/* 32768-frame boundary helper: maps Play+ fixed-point frame (>>15) into sample index. */
uint32_t a2d_map_q15_frame(uint32_t q15, uint32_t frames)
{
    uint64_t x = ((uint64_t)q15 * (uint64_t)frames) >> 15;
    if (x >= frames)
        x = frames ? frames - 1 : 0;
    return (uint32_t)x;
}
