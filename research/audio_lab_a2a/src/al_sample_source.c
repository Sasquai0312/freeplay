#include "al_native_source.h"
#include <string.h>

al_status al_sample_view_validate(const al_sample_view *v)
{
    uint32_t end;
    if (!v)
        return AL_ERR_PARAM;
    if (v->channels < 1 || v->channels > 2)
        return AL_ERR_UNSUPPORTED;
    if (!v->ch[0] || v->frames == 0)
        return AL_ERR_EMPTY;
    if (v->channels > 1 && !v->ch[1])
        return AL_ERR_FORMAT;
    if (!(v->rate > 0.0f) || v->rate < 8000.0f || v->rate > 96000.0f)
        return AL_ERR_UNSUPPORTED;
    end = v->end_frame ? v->end_frame : v->frames;
    if (v->start_frame >= end || end > v->frames)
        return AL_ERR_PARAM;
    if (v->frames > (UINT32_MAX / 4u))
        return AL_ERR_OVERFLOW;
    return AL_OK;
}

static al_status samp_info(void *ctx, al_source_info *out)
{
    al_sample_source *s = (al_sample_source *)ctx;
    uint32_t end = s->view.end_frame ? s->view.end_frame : s->view.frames;
    out->sample_rate = (uint32_t)(s->view.rate + 0.5f);
    out->channels = (uint16_t)s->view.channels;
    out->bits = 16;
    out->frame_count = end - s->view.start_frame;
    return AL_OK;
}

static al_status samp_read(void *ctx, int16_t *interleaved, uint32_t *nframes)
{
    al_sample_source *s = (al_sample_source *)ctx;
    uint32_t end, avail, want, i, c, ch;
    const int16_t *planes[2];
    if (s->cancel)
        return AL_ERR_CANCELLED;
    if (s->generation != s->expect_generation)
        return AL_ERR_IO; /* source invalidated / replaced */
    end = s->view.end_frame ? s->view.end_frame : s->view.frames;
    if (s->view.start_frame + s->pos >= end) {
        *nframes = 0;
        return AL_OK;
    }
    avail = end - (s->view.start_frame + s->pos);
    want = *nframes;
    if (want > avail)
        want = avail;
    ch = s->view.channels;
    planes[0] = s->view.ch[0] + s->view.start_frame + s->pos;
    planes[1] = (ch > 1) ? (s->view.ch[1] + s->view.start_frame + s->pos) : planes[0];
    for (i = 0; i < want; i++) {
        for (c = 0; c < ch; c++)
            interleaved[i * ch + c] = planes[c][i];
    }
    s->pos += want;
    *nframes = want;
    return AL_OK;
}

static int samp_cancelled(void *ctx)
{
    return ((al_sample_source *)ctx)->cancel != 0;
}

static const al_source_vt samp_vt = {samp_info, samp_read, samp_cancelled};

void al_sample_source_init(al_sample_source *s, const al_sample_view *v)
{
    memset(s, 0, sizeof(*s));
    if (v)
        s->view = *v;
}

void al_sample_source_as_source(al_sample_source *s, al_source *out)
{
    out->vt = &samp_vt;
    out->ctx = s;
}

void al_sample_source_cancel(al_sample_source *s)
{
    if (s)
        s->cancel = 1;
}

void al_sample_source_set_generation(al_sample_source *s, uint32_t gen)
{
    if (s)
        s->generation = gen;
}

/* Host layout image: 32-bit pointer fields store *synthetic* addresses matching
 * Play+ entry layout (device is 32-bit). Real PCM pointers live in chan_ptrs[].
 * On-device, begin/end are real ARM pointers into a std::vector<s16*>. */
#define AL_FAKE_VEC_BASE 0x00001000u

al_status al_pool_entry_build(al_pool_entry_image *img, const int16_t *ch0, const int16_t *ch1,
                              uint32_t channels, uint32_t frames, float rate, const char *name)
{
    uint32_t begin = AL_FAKE_VEC_BASE;
    uint32_t end;
    if (!img || !ch0 || channels < 1 || channels > 2 || frames == 0)
        return AL_ERR_PARAM;
    if (channels > 1 && !ch1)
        return AL_ERR_PARAM;
    memset(img, 0, sizeof(*img));
    img->chan_ptrs[0] = ch0;
    img->chan_ptrs[1] = channels > 1 ? ch1 : ch0;
    img->nchan = channels;
    end = begin + channels * 4u;
    memcpy(img->raw + AL_ENT_CH_BEGIN, &begin, 4);
    memcpy(img->raw + AL_ENT_CH_END, &end, 4);
    memcpy(img->raw + AL_ENT_FRAMES, &frames, 4);
    memcpy(img->raw + AL_ENT_RATE, &rate, 4);
    if (name) {
        size_t n = strlen(name);
        if (n > AL_POOL_ENTRY_SIZE - AL_ENT_NAME - 1)
            n = AL_POOL_ENTRY_SIZE - AL_ENT_NAME - 1;
        memcpy(img->raw + AL_ENT_NAME, name, n);
    }
    return AL_OK;
}

al_status al_pool_entry_parse(const al_pool_entry_image *img, al_sample_view *out)
{
    uint32_t begin, end, frames;
    float rate;
    uint32_t n;
    if (!img || !out)
        return AL_ERR_PARAM;
    memset(out, 0, sizeof(*out));
    memcpy(&begin, img->raw + AL_ENT_CH_BEGIN, 4);
    memcpy(&end, img->raw + AL_ENT_CH_END, 4);
    memcpy(&frames, img->raw + AL_ENT_FRAMES, 4);
    memcpy(&rate, img->raw + AL_ENT_RATE, 4);
    if (end < begin || ((end - begin) % 4u) != 0)
        return AL_ERR_FORMAT;
    n = (end - begin) / 4u;
    if (n == 0 || n > 2 || frames == 0)
        return AL_ERR_EMPTY;
    if (n != img->nchan)
        return AL_ERR_FORMAT;
    if (!img->chan_ptrs[0])
        return AL_ERR_EMPTY;
    out->channels = n;
    out->ch[0] = img->chan_ptrs[0];
    out->ch[1] = (n > 1 && img->chan_ptrs[1]) ? img->chan_ptrs[1] : img->chan_ptrs[0];
    out->frames = frames;
    out->rate = rate;
    out->name = (const char *)(img->raw + AL_ENT_NAME);
    out->start_frame = 0;
    out->end_frame = frames;
    return al_sample_view_validate(out);
}
