/* A2F S1 variant of research/audio_lab_a2c/src/al_rhythm_min.c: identical except the hop energy
 * accumulation and the hop RMS division, both narrowed to 32 bits inside the proven value range. */
#include "al_rhythm_min.h"
#include <string.h>

void alr_config_defaults(alr_config *c, uint32_t rate, uint16_t channels)
{
    memset(c, 0, sizeof(*c));
    c->sample_rate = rate ? rate : 44100;
    c->channels = channels ? channels : 1;
    c->hop = 0;
    c->sensitivity = 0.55f;
    c->silence_amp = 0.02f;
    c->min_onset_ms = 20.0f;
    c->rhythm_note = 36;
    c->default_velocity = 64;
}

size_t alr_state_bytes(void)
{
    return sizeof(alr_state);
}

alr_status alr_init(alr_state *s, const alr_config *c)
{
    if (!s || !c || c->sample_rate < 8000 || c->channels < 1 || c->channels > 2)
        return ALR_ERR_PARAM;
    memset(s, 0, sizeof(*s));
    s->cfg = *c;
    s->hop = c->hop ? c->hop : (uint16_t)(c->sample_rate / 100u); /* ~10 ms */
    if (s->hop < 32)
        s->hop = 32;
    s->min_onset_frames = (uint32_t)(c->min_onset_ms * 0.001f * (float)c->sample_rate + 0.5f);
    if (s->min_onset_frames < 1)
        s->min_onset_frames = 1;
    s->energy_ema = 0.0f;
    s->peak_energy = 1e-6f;
    return ALR_OK;
}

void alr_cancel(alr_state *s)
{
    if (s)
        s->cancel = 1;
}

alr_status alr_process(alr_state *s, const int16_t *interleaved, uint32_t nframes, alr_event *out,
                       uint32_t out_cap, uint32_t *out_count)
{
    uint32_t i, ch, emitted = 0;
    if (!s || !interleaved || !out_count)
        return ALR_ERR_PARAM;
    *out_count = 0;
    if (s->cancel)
        return ALR_ERR_CANCELLED;
    ch = s->cfg.channels;

    for (i = 0; i < nframes; i++) {
        int32_t acc = 0;
        uint32_t c;
        float rms, thresh, prev_ratio;
        for (c = 0; c < ch; c++) {
            int16_t v = interleaved[i * ch + c];
            acc += v < 0 ? -v : v;
        }
        /* mean abs over channels, Q0 int */
        /* Invariant: hop_energy_q <= hop_fill * 32768 and hop_fill <= hop <= 65535, so every partial sum
         * is < 2^31 and the 32-bit sum equals the 64-bit one (ARITHMETIC_EQUIVALENCE_REPORT.md). */
        s->hop_energy_q = (uint32_t)s->hop_energy_q + (uint32_t)(acc / (int32_t)ch);
        s->hop_fill++;
        s->frame++;

        if (s->hop_fill < s->hop)
            continue;

        /* Same invariant: the 32-bit quotient equals the 64-bit one; no __aeabi_uldivmod / __aeabi_ul2f. */
        rms = (float)((uint32_t)s->hop_energy_q / s->hop_fill) / 32768.0f;
        s->hop_fill = 0;
        s->hop_energy_q = 0;
        if (rms > s->peak_energy)
            s->peak_energy = rms;
        s->energy_ema = 0.85f * s->energy_ema + 0.15f * rms;
        thresh = s->energy_ema * (1.7f - 1.0f * s->cfg.sensitivity) + s->cfg.silence_amp;
        prev_ratio = 1.2f + 0.6f * (1.0f - s->cfg.sensitivity);

        if (rms > thresh && rms > s->cfg.silence_amp &&
            (s->frame >= s->last_onset_frame + s->min_onset_frames) &&
            (!s->have_onset || rms > s->last_onset_energy * 0.8f) &&
            (rms > s->energy_ema * prev_ratio || !s->have_onset ||
             s->energy_ema < s->cfg.silence_amp * 2.0f)) {
            alr_event ev;
            float conf = rms / (s->peak_energy + 1e-9f);
            float vel_f;
            if (conf > 1.0f)
                conf = 1.0f;
            if (emitted >= out_cap)
                return ALR_ERR_CAPACITY;
            memset(&ev, 0, sizeof(ev));
            ev.onset_frame = s->frame > s->hop ? s->frame - s->hop : 0;
            ev.midi = s->cfg.rhythm_note;
            ev.onset_conf = conf;
            vel_f = 24.0f + 103.0f * conf;
            ev.velocity = (uint8_t)(vel_f > 127.0f ? 127.0f : vel_f);
            if (ev.velocity < 1)
                ev.velocity = s->cfg.default_velocity;
            if (out)
                out[emitted] = ev;
            emitted++;
            s->events_emitted++;
            s->last_onset_frame = ev.onset_frame;
            s->last_onset_energy = rms;
            s->have_onset = 1;
        }
    }
    *out_count = emitted;
    return ALR_OK;
}
