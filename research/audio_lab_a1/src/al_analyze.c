#include "audio_lab.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>

static uint8_t freq_to_midi(float freq, float a4, float *cents_out)
{
    float n, nearest, cents;
    int midi;
    if (freq <= 0.0f) {
        if (cents_out)
            *cents_out = 0.0f;
        return 0;
    }
    n = 69.0f + 12.0f * log2f(freq / a4);
    midi = (int)lrintf(n);
    if (midi < 0)
        midi = 0;
    if (midi > 127)
        midi = 127;
    nearest = (float)midi;
    cents = (n - nearest) * 100.0f;
    if (cents_out)
        *cents_out = cents;
    return (uint8_t)midi;
}

static float mono_from_interleaved(const int16_t *in, uint32_t frame, uint16_t ch, int channel_select,
                                   int downmix, int *phase_warn)
{
    float L, R;
    if (ch == 1)
        return (float)in[frame] / 32768.0f;
    L = (float)in[frame * 2u] / 32768.0f;
    R = (float)in[frame * 2u + 1u] / 32768.0f;
    if (channel_select == 0)
        return L;
    if (channel_select == 1)
        return R;
    if (downmix) {
        if (phase_warn && ((L > 0.05f && R < -0.05f) || (L < -0.05f && R > 0.05f)))
            *phase_warn = 1;
        return 0.5f * (L + R);
    }
    return L;
}

static uint32_t auto_window(uint32_t rate, float min_hz)
{
    uint32_t need = (uint32_t)(rate / min_hz) * 2u + 64u;
    if (need < 512)
        need = 512;
    if (need > AL_WINDOW_MAX)
        need = AL_WINDOW_MAX;
    /* Prefer power-of-two-ish sizes for cache friendliness */
    if (need > 2048)
        return 4096;
    if (need > 1024)
        return 2048;
    return 1024;
}

static uint32_t auto_hop(uint32_t window)
{
    uint32_t h = window / 4u;
    if (h < 64)
        h = 64;
    if (h > AL_HOP_MAX)
        h = AL_HOP_MAX;
    return h;
}

static int push_note(al_result *out, const al_note *n)
{
    if (out->count >= out->capacity)
        return 0;
    out->notes[out->count++] = *n;
    out->warnings_or |= n->warnings;
    return 1;
}

al_status al_analyze(const al_source *src, const al_config *cfg_in, al_scratch *scratch,
                     al_result *out)
{
    al_config cfg;
    al_source_info info;
    al_status st;
    uint32_t window, hop, rate, ch;
    uint32_t filled = 0;
    uint32_t global_frame = 0;
    uint32_t min_onset_frames, min_note_frames;
    float silence_amp;
    float energy_ema = 0.0f;
    float peak_energy = 1e-9f;
    float last_onset_energy = 0.0f;
    uint32_t last_onset_frame = 0;
    int have_onset = 0;
    int in_note = 0;
    al_note cur;
    float smooth_freq = 0.0f;
    uint32_t ering_i = 0;
    int clipped = 0;
    int phase_seen = 0;
    uint32_t max_notes;

    if (!src || !cfg_in || !scratch || !out || !out->notes)
        return AL_ERR_PARAM;
    if (!scratch->window || !scratch->yin || !scratch->read_buf)
        return AL_ERR_PARAM;

    cfg = *cfg_in;
    if (cfg.max_notes == 0 || cfg.max_notes > AL_NOTES_MAX)
        cfg.max_notes = AL_NOTES_MAX;
    max_notes = cfg.max_notes;
    if (out->capacity > max_notes)
        out->capacity = max_notes;

    st = al_source_info_get(src, &info);
    if (st != AL_OK)
        return st;
    if (info.sample_rate < 8000 || info.sample_rate > 96000)
        return AL_ERR_UNSUPPORTED;
    if (info.channels < 1 || info.channels > AL_CHANNELS_MAX)
        return AL_ERR_UNSUPPORTED;
    if (info.bits != 0 && info.bits != 16)
        return AL_ERR_UNSUPPORTED;

    rate = info.sample_rate;
    ch = info.channels;
    window = cfg.window ? cfg.window : auto_window(rate, cfg.min_hz);
    hop = cfg.hop ? cfg.hop : auto_hop(window);
    if (window > scratch->window_cap || window > scratch->yin_cap)
        return AL_ERR_PARAM;
    if (hop == 0 || hop > window)
        return AL_ERR_PARAM;

    min_onset_frames = (uint32_t)(cfg.min_onset_ms * 0.001f * (float)rate + 0.5f);
    min_note_frames = (uint32_t)(cfg.min_note_ms * 0.001f * (float)rate + 0.5f);
    if (min_onset_frames < 1)
        min_onset_frames = 1;
    if (min_note_frames < 1)
        min_note_frames = 1;
    silence_amp = powf(10.0f, cfg.silence_db / 20.0f);

    out->count = 0;
    out->frames_processed = 0;
    out->sample_rate = rate;
    out->peak_scratch_bytes = (uint32_t)al_scratch_bytes();
    out->warnings_or = 0;
    memset(&cur, 0, sizeof(cur));
    memset(scratch->window, 0, window * sizeof(float));
    memset(scratch->energy_ring, 0, scratch->energy_cap * sizeof(float));

    for (;;) {
        uint32_t want = hop;
        uint32_t got;
        uint32_t i;
        float e = 0.0f;
        float rms;
        int phase_warn = 0;
        float thresh;
        int is_onset = 0;
        float freq = 0.0f, conf = 0.0f;

        if (cfg.max_input_frames && global_frame >= cfg.max_input_frames)
            break;

        got = want;
        if (got > AL_READ_FRAMES_MAX)
            got = AL_READ_FRAMES_MAX;
        st = al_source_read(src, scratch->read_buf, &got);
        if (st == AL_ERR_CANCELLED)
            return AL_ERR_CANCELLED;
        if (st != AL_OK)
            return st;
        if (got == 0)
            break;

        /* Shift window left by got (streaming); append new mono samples */
        if (filled + got > window) {
            uint32_t shift = filled + got - window;
            if (shift > filled)
                shift = filled;
            memmove(scratch->window, scratch->window + shift, (filled - shift) * sizeof(float));
            filled -= shift;
        }

        for (i = 0; i < got; i++) {
            float s;
            int16_t rawL = scratch->read_buf[i * ch];
            if (rawL == -32768 || rawL == 32767)
                clipped = 1;
            if (ch == 2) {
                int16_t rawR = scratch->read_buf[i * ch + 1];
                if (rawR == -32768 || rawR == 32767)
                    clipped = 1;
            }
            s = mono_from_interleaved(scratch->read_buf, i, (uint16_t)ch, cfg.channel_select,
                                      cfg.downmix, &phase_warn);
            if (phase_warn)
                phase_seen = 1;
            scratch->window[filled++] = s;
            e += s * s;
            if (cfg.max_input_frames && global_frame + i + 1 > cfg.max_input_frames) {
                got = i + 1;
                break;
            }
        }

        /* Mean removal approximates DC block without persistent filter state. */
        if (cfg.dc_block && filled > 0) {
            float mean = 0.0f;
            uint32_t j;
            for (j = 0; j < filled; j++)
                mean += scratch->window[j];
            mean /= (float)filled;
            for (j = 0; j < filled; j++)
                scratch->window[j] -= mean;
        }

        rms = sqrtf(e / (float)(got ? got : 1u));
        if (rms > peak_energy)
            peak_energy = rms;
        energy_ema = 0.9f * energy_ema + 0.1f * rms;
        scratch->energy_ring[ering_i % scratch->energy_cap] = rms;
        ering_i++;

        thresh = energy_ema * (1.6f - 0.9f * cfg.onset_sensitivity) + silence_amp * 0.5f;
        if (rms > thresh && rms > silence_amp &&
            (global_frame == 0 || global_frame + got >= last_onset_frame + min_onset_frames) &&
            rms >= last_onset_energy * 0.85f) {
            /* rising edge vs previous hop */
            float prev = scratch->energy_ring[(ering_i + scratch->energy_cap - 2) % scratch->energy_cap];
            if (rms > prev * (1.15f + 0.5f * (1.0f - cfg.onset_sensitivity)) || !have_onset ||
                global_frame == 0) {
                is_onset = 1;
            }
        }
        /* Absolute threshold for strong isolated tones starting after silence */
        if (!is_onset && rms > silence_amp * 4.0f && energy_ema < silence_amp * 2.0f &&
            global_frame + got >= last_onset_frame + min_onset_frames) {
            is_onset = 1;
        }

        if (cfg.mode == AL_MODE_RHYTHM) {
            if (is_onset) {
                al_note n;
                float vel_f;
                memset(&n, 0, sizeof(n));
                n.onset_frame = global_frame;
                n.duration_frames = min_note_frames;
                n.midi = cfg.rhythm_note;
                n.freq_hz = 0.0f;
                n.cents = 0.0f;
                n.pitch_conf = 1.0f;
                n.onset_conf = rms / (peak_energy + 1e-9f);
                if (n.onset_conf > 1.0f)
                    n.onset_conf = 1.0f;
                vel_f = 20.0f + 107.0f * n.onset_conf;
                n.velocity = (uint8_t)(vel_f < 1.0f ? cfg.default_velocity : vel_f);
                if (n.velocity < 1)
                    n.velocity = cfg.default_velocity;
                if (clipped)
                    n.warnings |= AL_WARN_CLIPPED_INPUT;
                if (!push_note(out, &n)) {
                    out->warnings_or |= AL_WARN_TRUNCATED_MAP;
                    break;
                }
                last_onset_frame = global_frame;
                last_onset_energy = rms;
                have_onset = 1;
            }
            global_frame += got;
            out->frames_processed = global_frame;
            continue;
        }

        /* Melody mode */
        if (filled >= window / 2u) {
            uint32_t use_n = filled < window ? filled : window;
            float *x = scratch->window + (filled - use_n);
            if (cfg.pitch_algo == AL_PITCH_NACF)
                st = al_pitch_nacf(x, use_n, (float)rate, cfg.min_hz, cfg.max_hz, &freq, &conf,
                                   scratch->yin);
            else
                st = al_pitch_yin(x, use_n, (float)rate, cfg.min_hz, cfg.max_hz, &freq, &conf,
                                  scratch->yin);
            if (st != AL_OK)
                return st;

            /* Octave error guard: if half/double has higher harmonic energy preference */
            if (freq > 0.0f && conf >= cfg.pitch_conf_min * 0.8f) {
                float f2 = freq * 2.0f;
                float fh = freq * 0.5f;
                if (f2 <= cfg.max_hz && conf < 0.9f) {
                    /* prefer lower octave for bass-rich signals when window supports it */
                    if (freq > cfg.min_hz * 2.5f && rms > silence_amp) {
                        float conf2 = 0.0f, freq_try = 0.0f;
                        al_pitch_yin(x, use_n, (float)rate, cfg.min_hz, freq * 0.75f, &freq_try,
                                     &conf2, scratch->yin);
                        if (freq_try > 0.0f && conf2 >= conf * 0.95f &&
                            fabsf(freq_try - fh) / (fh + 1e-9f) < 0.05f) {
                            freq = freq_try;
                            conf = conf2;
                            cur.warnings |= AL_WARN_OCTAVE_CORRECTED;
                        }
                    }
                }
                (void)f2;
            }

            if (cfg.pitch_smooth > 0.0f && freq > 0.0f && conf >= cfg.pitch_conf_min) {
                if (smooth_freq <= 0.0f)
                    smooth_freq = freq;
                else
                    smooth_freq = cfg.pitch_smooth * smooth_freq + (1.0f - cfg.pitch_smooth) * freq;
                freq = smooth_freq;
            }
        }

        /* Start or re-attack a pitched note when onset fires or sustained tone becomes pitched. */
        if (!in_note && cfg.mode == AL_MODE_MELODY && conf >= cfg.pitch_conf_min && freq > 0.0f &&
            rms > silence_amp * 1.5f) {
            float cents = 0.0f;
            memset(&cur, 0, sizeof(cur));
            cur.onset_frame = have_onset && global_frame - last_onset_frame < min_onset_frames
                                  ? last_onset_frame
                                  : global_frame;
            if (is_onset)
                cur.onset_frame = global_frame;
            cur.freq_hz = freq;
            cur.midi = freq_to_midi(freq, cfg.a4_hz, &cents);
            cur.cents = cents;
            cur.pitch_conf = conf;
            cur.onset_conf = rms / (peak_energy + 1e-9f);
            {
                float vel_f = 20.0f + 107.0f * (rms / (peak_energy + 1e-9f));
                if (vel_f > 127.0f)
                    vel_f = 127.0f;
                cur.velocity = (uint8_t)vel_f;
                if (cur.velocity < 1)
                    cur.velocity = cfg.default_velocity;
            }
            if (clipped)
                cur.warnings |= AL_WARN_CLIPPED_INPUT;
            if (phase_seen)
                cur.warnings |= AL_WARN_PHASE_CANCEL;
            if (conf < 0.85f)
                cur.warnings |= AL_WARN_LOW_PITCH_CONF;
            in_note = 1;
            last_onset_frame = cur.onset_frame;
            last_onset_energy = rms;
            have_onset = 1;
            smooth_freq = freq;
        } else if (is_onset && in_note) {
            /* re-attack: close previous, open new (repeated notes) */
            cur.duration_frames = global_frame - cur.onset_frame;
            if (cur.duration_frames >= min_note_frames) {
                if (!push_note(out, &cur)) {
                    out->warnings_or |= AL_WARN_TRUNCATED_MAP;
                    break;
                }
            }
            if (cfg.mode == AL_MODE_MELODY && conf >= cfg.pitch_conf_min && freq > 0.0f) {
                float cents = 0.0f;
                memset(&cur, 0, sizeof(cur));
                cur.onset_frame = global_frame;
                cur.freq_hz = freq;
                cur.midi = freq_to_midi(freq, cfg.a4_hz, &cents);
                cur.cents = cents;
                cur.pitch_conf = conf;
                cur.onset_conf = rms / (peak_energy + 1e-9f);
                {
                    float vel_f = 20.0f + 107.0f * (rms / (peak_energy + 1e-9f));
                    cur.velocity = (uint8_t)(vel_f > 127.0f ? 127.0f : vel_f);
                }
                in_note = 1;
                smooth_freq = freq;
            } else {
                in_note = 0;
            }
            last_onset_frame = global_frame;
            last_onset_energy = rms;
            have_onset = 1;
        } else if (is_onset) {
            last_onset_frame = global_frame;
            last_onset_energy = rms;
            have_onset = 1;
        } else if (in_note) {
            /* update pitch while note continues */
            if (conf >= cfg.pitch_conf_min && freq > 0.0f) {
                float cents = 0.0f;
                uint8_t midi = freq_to_midi(freq, cfg.a4_hz, &cents);
                /* legato / repeated: if midi jumps by >1 and energy dip, split */
                if (midi != cur.midi && abs((int)midi - (int)cur.midi) >= 1 &&
                    rms > silence_amp) {
                    /* pitch change mid-note → close and reopen for melodic motion */
                    cur.duration_frames = global_frame - cur.onset_frame;
                    if (cur.duration_frames >= min_note_frames) {
                        if (!push_note(out, &cur)) {
                            out->warnings_or |= AL_WARN_TRUNCATED_MAP;
                            break;
                        }
                    }
                    memset(&cur, 0, sizeof(cur));
                    cur.onset_frame = global_frame;
                    cur.freq_hz = freq;
                    cur.midi = midi;
                    cur.cents = cents;
                    cur.pitch_conf = conf;
                    cur.onset_conf = 0.5f;
                    {
                        float vel_f = 20.0f + 107.0f * (rms / (peak_energy + 1e-9f));
                        cur.velocity = (uint8_t)(vel_f > 127.0f ? 127.0f : vel_f);
                    }
                    last_onset_frame = global_frame;
                } else {
                    cur.freq_hz = 0.7f * cur.freq_hz + 0.3f * freq;
                    cur.midi = freq_to_midi(cur.freq_hz, cfg.a4_hz, &cents);
                    cur.cents = cents;
                    if (conf > cur.pitch_conf)
                        cur.pitch_conf = conf;
                }
            } else if (rms < silence_amp) {
                cur.duration_frames = global_frame - cur.onset_frame;
                if (cur.duration_frames >= min_note_frames) {
                    if (!push_note(out, &cur)) {
                        out->warnings_or |= AL_WARN_TRUNCATED_MAP;
                        break;
                    }
                } else {
                    cur.warnings |= AL_WARN_SHORT_NOTE;
                }
                in_note = 0;
                smooth_freq = 0.0f;
            }
        }

        global_frame += got;
        out->frames_processed = global_frame;
    }

    if (in_note) {
        cur.duration_frames = global_frame - cur.onset_frame;
        if (cur.duration_frames >= min_note_frames)
            push_note(out, &cur);
    }

    if (phase_seen)
        out->warnings_or |= AL_WARN_PHASE_CANCEL;
    if (clipped)
        out->warnings_or |= AL_WARN_CLIPPED_INPUT;

    if (out->count == 0 && out->frames_processed > 0)
        return AL_OK; /* silence / no detections is valid */
    return AL_OK;
}
