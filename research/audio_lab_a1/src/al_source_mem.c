#include "audio_lab.h"

static al_status mem_info(void *ctx, al_source_info *out)
{
    al_mem_source *m = (al_mem_source *)ctx;
    out->sample_rate = m->sample_rate;
    out->channels = m->channels;
    out->bits = 16;
    out->frame_count = m->frames;
    return AL_OK;
}

static al_status mem_read(void *ctx, int16_t *interleaved, uint32_t *nframes)
{
    al_mem_source *m = (al_mem_source *)ctx;
    uint32_t want = *nframes;
    uint32_t left;
    uint32_t i;
    uint32_t ch = m->channels;
    if (m->cancel)
        return AL_ERR_CANCELLED;
    if (m->pos >= m->frames) {
        *nframes = 0;
        return AL_OK;
    }
    left = m->frames - m->pos;
    if (want > left)
        want = left;
    for (i = 0; i < want * ch; i++)
        interleaved[i] = m->interleaved[m->pos * ch + i];
    m->pos += want;
    *nframes = want;
    return AL_OK;
}

static int mem_cancelled(void *ctx)
{
    return ((al_mem_source *)ctx)->cancel != 0;
}

static const al_source_vt mem_vt = {mem_info, mem_read, mem_cancelled};

void al_mem_source_init(al_mem_source *m, const int16_t *pcm, uint32_t frames, uint32_t rate,
                        uint16_t channels)
{
    m->interleaved = pcm;
    m->frames = frames;
    m->pos = 0;
    m->sample_rate = rate;
    m->channels = channels;
    m->cancel = 0;
}

void al_mem_source_as_source(al_mem_source *m, al_source *out)
{
    out->vt = &mem_vt;
    out->ctx = m;
}

void al_mem_source_cancel(al_mem_source *m)
{
    m->cancel = 1;
}
