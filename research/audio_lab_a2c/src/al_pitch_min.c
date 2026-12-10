#include "al_pitch_min.h"
#include <math.h>
#include <string.h>

void alp_config_bass_defaults(alp_config *c, uint32_t rate)
{
    memset(c, 0, sizeof(*c));
    c->sample_rate = rate ? rate : 44100;
    c->min_hz = 32.703f; /* MIDI 24 */
    c->max_hz = 200.0f;  /* covers through MIDI ~55; advertised bass band 24–48 */
    c->a4_hz = 440.0f;
    c->conf_min = 0.45f;
    c->silence_amp = 0.015f;
    c->downsample = 4; /* 44100/4 → Nyquist 5512; pitch ≤200 Hz OK */
    c->hop = 1024;     /* original-rate hop between estimates */
}

size_t alp_state_bytes(void)
{
    return sizeof(alp_state);
}

alp_status alp_init(alp_state *s, const alp_config *c)
{
    uint32_t need;
    float rate_ds;
    if (!s || !c || c->sample_rate < 8000 || c->min_hz <= 0 || c->max_hz <= c->min_hz)
        return ALP_ERR_PARAM;
    memset(s, 0, sizeof(*s));
    s->cfg = *c;
    if (!s->cfg.downsample)
        s->cfg.downsample = 1;
    rate_ds = (float)c->sample_rate / (float)s->cfg.downsample;
    /* Two periods of lowest pitch + margin for AMDF. */
    need = (uint32_t)(2.2f * rate_ds / c->min_hz) + 16u;
    if (need > ALP_RING_MAX)
        need = ALP_RING_MAX;
    if (need < 128)
        need = 128;
    s->ring_cap = (uint16_t)need;
    s->hop_left = 0; /* estimate as soon as ring is ready */
    return ALP_OK;
}

void alp_cancel(alp_state *s)
{
    if (s)
        s->cancel = 1;
}

static uint8_t hz_to_midi(float hz, float a4)
{
    float n;
    int m;
    if (hz <= 0)
        return 0;
    n = 69.0f + 12.0f * log2f(hz / a4);
    m = (int)lrintf(n);
    if (m < 0)
        m = 0;
    if (m > 127)
        m = 127;
    return (uint8_t)m;
}

/* Normalized AMDF with preference for longer periods (bass fundamental bias). */
static void estimate(alp_state *s, float *hz_out, float *conf_out)
{
    uint32_t n = s->ring_n;
    uint32_t ds = s->cfg.downsample;
    float rate_ds = (float)s->cfg.sample_rate / (float)ds;
    uint32_t tau_min = (uint32_t)(rate_ds / s->cfg.max_hz);
    uint32_t tau_max = (uint32_t)(rate_ds / s->cfg.min_hz);
    uint32_t tau, t, best_tau = 0;
    float best_score = 1e30f, energy = 0.0f, mean_abs = 0.0f;
    if (tau_min < 2)
        tau_min = 2;
    if (tau_max + 8 > n)
        tau_max = n > 8 ? n - 8 : 0;
    if (tau_max <= tau_min) {
        *hz_out = 0;
        *conf_out = 0;
        return;
    }
    for (t = 0; t < n; t++) {
        float x = (float)s->ring[t];
        energy += x * x;
        mean_abs += x < 0 ? -x : x;
    }
    mean_abs /= (float)n;
    if (mean_abs < 200.0f) {
        *hz_out = 0;
        *conf_out = 0;
        return;
    }
    for (tau = tau_min; tau <= tau_max; tau++) {
        float sum = 0.0f;
        uint32_t cnt = n - tau;
        float amdf, score;
        for (t = 0; t < cnt; t++) {
            float d = (float)s->ring[t] - (float)s->ring[t + tau];
            sum += d < 0 ? -d : d;
        }
        amdf = sum / ((float)cnt * (mean_abs + 1e-6f));
        /* Mild longer-lag preference to reduce octave-up errors without inviting
         * subharmonics on sustained mid-bass tones. */
        score = amdf * (1.0f - 0.05f * ((float)tau / (float)tau_max));
        if (score < best_score) {
            best_score = score;
            best_tau = tau;
        }
    }
    if (!best_tau) {
        *hz_out = 0;
        *conf_out = 0;
        return;
    }
    *hz_out = rate_ds / (float)best_tau;
    *conf_out = 1.0f - best_score;
    if (*conf_out < 0)
        *conf_out = 0;
    if (*conf_out > 1)
        *conf_out = 1;
    (void)energy;
}

static alp_status emit_cur(alp_state *s, alp_note *out, uint32_t out_cap, uint32_t *emitted)
{
    if (!s->in_note)
        return ALP_OK;
    s->cur.duration_frames = s->frame - s->cur.onset_frame;
    if (s->cur.duration_frames < s->cfg.sample_rate / 20u) { /* <50ms drop */
        s->in_note = 0;
        return ALP_OK;
    }
    if (*emitted >= out_cap)
        return ALP_ERR_CAPACITY;
    out[(*emitted)++] = s->cur;
    s->in_note = 0;
    return ALP_OK;
}

alp_status alp_process(alp_state *s, const int16_t *mono, uint32_t nframes, alp_note *out, uint32_t out_cap,
                       uint32_t *out_count)
{
    uint32_t i, emitted = 0;
    uint32_t hop_ds;
    alp_status st;
    if (!s || !mono || !out_count)
        return ALP_ERR_PARAM;
    *out_count = 0;
    if (s->cancel)
        return ALP_ERR_CANCELLED;

    hop_ds = s->cfg.hop / s->cfg.downsample;
    if (hop_ds < 32)
        hop_ds = 32;

    for (i = 0; i < nframes; i++) {
        int16_t x = mono[i];
        float amp = (x < 0 ? -x : x) / 32768.0f;
        s->amp_ema = 0.98f * s->amp_ema + 0.02f * amp;
        s->ds_acc += (float)x;
        s->ds_fill++;
        s->frame++;

        /* Amplitude onset marker (original-rate). */
        if (!s->voiced && amp > s->cfg.silence_amp * 2.5f && amp > s->amp_ema * 1.8f) {
            s->voiced = 1;
            s->pending_onset = s->frame;
        } else if (s->voiced && amp < s->cfg.silence_amp) {
            s->voiced = 0;
        }

        if (s->ds_fill < s->cfg.downsample)
            continue;
        {
            int16_t y = (int16_t)(s->ds_acc / (float)s->cfg.downsample);
            s->ds_acc = 0;
            s->ds_fill = 0;
            if (s->ring_n < s->ring_cap)
                s->ring[s->ring_n++] = y;
            else {
                memmove(s->ring, s->ring + 1, (s->ring_cap - 1) * sizeof(int16_t));
                s->ring[s->ring_cap - 1] = y;
            }
        }
        if (s->hop_left)
            s->hop_left--;
        if (s->hop_left)
            continue;
        if (s->ring_n < (uint16_t)(s->ring_cap * 3 / 4))
            continue;
        s->hop_left = hop_ds;

        {
            float hz = 0, conf = 0;
            estimate(s, &hz, &conf);

            if (amp < s->cfg.silence_amp) {
                st = emit_cur(s, out, out_cap, &emitted);
                if (st != ALP_OK) {
                    *out_count = emitted;
                    return st;
                }
                s->smooth_hz = 0;
                continue;
            }
            if (conf >= s->cfg.conf_min && hz >= s->cfg.min_hz && hz <= s->cfg.max_hz) {
                uint8_t midi;
                if (s->smooth_hz <= 0)
                    s->smooth_hz = hz;
                else
                    s->smooth_hz = 0.85f * s->smooth_hz + 0.15f * hz;
                midi = hz_to_midi(s->smooth_hz, s->cfg.a4_hz);
                if (!s->in_note) {
                    memset(&s->cur, 0, sizeof(s->cur));
                    s->cur.onset_frame = s->pending_onset ? s->pending_onset : s->frame;
                    s->pending_onset = 0;
                    s->cur.freq_hz = s->smooth_hz;
                    s->cur.midi = midi;
                    s->cur.conf = conf;
                    s->cur.velocity = (uint8_t)(40.0f + 80.0f * amp);
                    if (s->cur.velocity > 127)
                        s->cur.velocity = 127;
                    s->in_note = 1;
                    s->cand_midi = midi;
                    s->cand_count = 0;
                } else {
                    /* Compact bass profile: keep MIDI locked until silence/finish.
                     * Mid-note AMDF wander is reported as accuracy loss vs A1 YIN. */
                    (void)midi;
                    if (conf > s->cur.conf)
                        s->cur.conf = conf;
                }
            }
        }
    }
    *out_count = emitted;
    return ALP_OK;
}

alp_status alp_finish(alp_state *s, alp_note *out, uint32_t out_cap, uint32_t *out_count)
{
    uint32_t emitted = 0;
    alp_status st;
    if (!s || !out_count)
        return ALP_ERR_PARAM;
    *out_count = 0;
    st = emit_cur(s, out, out_cap, &emitted);
    *out_count = emitted;
    return st;
}
