#include "audio_lab.h"
#include <string.h>

void al_config_defaults(al_config *c)
{
    if (!c)
        return;
    memset(c, 0, sizeof(*c));
    c->mode = AL_MODE_MELODY;
    c->pitch_algo = AL_PITCH_YIN;
    c->a4_hz = 440.0f;
    c->min_hz = 32.703f; /* C1 */
    c->max_hz = 1000.0f;
    c->window = 0;
    c->hop = 0;
    c->pitch_conf_min = 0.75f;
    c->onset_sensitivity = 0.45f;
    c->silence_db = -48.0f;
    c->min_note_ms = 40.0f;
    c->min_onset_ms = 50.0f;
    c->pitch_smooth = 0.35f;
    c->dc_block = 1;
    c->downmix = 1;
    c->channel_select = -1;
    c->rhythm_note = 36; /* C2 kick-like default */
    c->default_velocity = 64;
    c->max_notes = AL_NOTES_MAX;
    c->max_input_frames = 0;
}

void al_result_init(al_result *r, al_note *storage, uint32_t capacity)
{
    if (!r)
        return;
    r->notes = storage;
    r->capacity = capacity;
    r->count = 0;
    r->frames_processed = 0;
    r->sample_rate = 0;
    r->peak_scratch_bytes = 0;
    r->warnings_or = 0;
}

void al_map_config_defaults(al_map_config *m)
{
    if (!m)
        return;
    memset(m, 0, sizeof(*m));
    m->steps = 16;
    m->ticks_per_step = 480;
    m->dest_bpm = 120.0f;
    m->source_bpm = 0.0f;
    m->time_mode = AL_TIME_PRESERVE;
    m->quantize = 1;
    m->channel = 0;
    m->subdivision = 1;
}

void al_map_result_init(al_map_result *r, al_gen_event *storage, uint32_t capacity)
{
    if (!r)
        return;
    r->events = storage;
    r->capacity = capacity;
    r->count = 0;
    r->truncated = 0;
    r->collisions = 0;
    r->warnings = 0;
}

size_t al_scratch_bytes(void)
{
    /* window + yin + energy history + read buffer */
    return (size_t)AL_WINDOW_MAX * sizeof(float) * 2u +
           (size_t)64u * sizeof(float) +
           (size_t)AL_READ_FRAMES_MAX * AL_CHANNELS_MAX * sizeof(int16_t) + 64u;
}

al_status al_scratch_bind(al_scratch *s, void *mem, size_t bytes)
{
    unsigned char *p;
    size_t need = al_scratch_bytes();
    if (!s || !mem || bytes < need)
        return AL_ERR_PARAM;
    p = (unsigned char *)mem;
    s->window = (float *)(void *)p;
    p += AL_WINDOW_MAX * sizeof(float);
    s->yin = (float *)(void *)p;
    p += AL_WINDOW_MAX * sizeof(float);
    s->energy_ring = (float *)(void *)p;
    p += 64u * sizeof(float);
    s->read_buf = (int16_t *)(void *)p;
    s->window_cap = AL_WINDOW_MAX;
    s->yin_cap = AL_WINDOW_MAX;
    s->energy_cap = 64u;
    s->read_cap = AL_READ_FRAMES_MAX * AL_CHANNELS_MAX;
    return AL_OK;
}
