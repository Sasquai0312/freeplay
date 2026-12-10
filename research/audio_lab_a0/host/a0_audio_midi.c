/* A0 host-only proof: bounded WAV → onsets + monophonic pitch → note list.
 * Isolated from production firmware. No malloc in the analysis hot path beyond
 * a fixed working buffer. Build: see README.md in this directory. */
#define _POSIX_C_SOURCE 200809L
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define MAX_FRAMES (48000 * 8)
#define MAX_ONSETS 256
#define MAX_NOTES 128
#define GEN_TPS 480u

typedef struct {
    int16_t *pcm; /* mono planar */
    uint32_t frames;
    uint32_t rate;
    uint32_t channels_in;
} pcm_buf;

typedef struct {
    uint32_t frame;
    float energy;
} onset;

typedef struct {
    uint32_t onset_frame;
    uint32_t end_frame;
    float freq_hz;
    float conf;
    uint8_t midi;
    uint8_t velocity;
} note;

typedef struct {
    uint32_t tick;
    uint8_t note;
    uint8_t velocity;
    uint32_t duration;
} gen_like;

static float work_f[MAX_FRAMES];
static float yin_buf[2048];

static int read_wav(const char *path, pcm_buf *out)
{
    FILE *f = fopen(path, "rb");
    uint8_t hdr[44];
    uint32_t rate, byte_rate, data_bytes, i, nframes;
    uint16_t channels, bits, fmt;
    int16_t *raw;
    if (!f)
        return -1;
    if (fread(hdr, 1, 44, f) != 44) {
        fclose(f);
        return -2;
    }
    if (memcmp(hdr, "RIFF", 4) || memcmp(hdr + 8, "WAVE", 4) || memcmp(hdr + 12, "fmt ", 4)) {
        fclose(f);
        return -3;
    }
    fmt = (uint16_t)(hdr[20] | (hdr[21] << 8));
    channels = (uint16_t)(hdr[22] | (hdr[23] << 8));
    rate = (uint32_t)(hdr[24] | (hdr[25] << 8) | (hdr[26] << 16) | (hdr[27] << 24));
    byte_rate = (uint32_t)(hdr[28] | (hdr[29] << 8) | (hdr[30] << 16) | (hdr[31] << 24));
    bits = (uint16_t)(hdr[34] | (hdr[35] << 8));
    if (memcmp(hdr + 36, "data", 4)) {
        fclose(f);
        return -4; /* only simple 44-byte headers */
    }
    data_bytes = (uint32_t)(hdr[40] | (hdr[41] << 8) | (hdr[42] << 16) | (hdr[43] << 24));
    (void)byte_rate;
    if (fmt != 1 || bits != 16 || channels < 1 || channels > 2 || rate < 8000 || rate > 96000) {
        fclose(f);
        return -5;
    }
    nframes = data_bytes / (channels * 2u);
    if (nframes == 0 || nframes > MAX_FRAMES) {
        fclose(f);
        return -6;
    }
    raw = (int16_t *)malloc(data_bytes);
    out->pcm = (int16_t *)malloc(nframes * sizeof(int16_t));
    if (!raw || !out->pcm) {
        free(raw);
        free(out->pcm);
        fclose(f);
        return -7;
    }
    if (fread(raw, 1, data_bytes, f) != data_bytes) {
        free(raw);
        free(out->pcm);
        fclose(f);
        return -8;
    }
    fclose(f);
    for (i = 0; i < nframes; i++) {
        if (channels == 1)
            out->pcm[i] = raw[i];
        else {
            int32_t s = (int32_t)raw[i * 2] + (int32_t)raw[i * 2 + 1];
            out->pcm[i] = (int16_t)(s / 2);
        }
    }
    free(raw);
    out->frames = nframes;
    out->rate = rate;
    out->channels_in = channels;
    return 0;
}

static uint32_t detect_onsets(const pcm_buf *b, onset *out, uint32_t cap)
{
    uint32_t win = b->rate / 100; /* 10 ms */
    uint32_t hop = win / 2;
    uint32_t i, n = 0;
    float prev = 0.0f, mean, thr_flux, thr_abs;
    double sum = 0.0;
    uint32_t count = 0;
    int armed = 1;
    if (win < 32)
        win = 32;
    if (hop < 16)
        hop = 16;
    for (i = 0; i + win < b->frames; i += hop) {
        uint32_t j;
        double e = 0.0;
        for (j = 0; j < win; j++) {
            float x = (float)b->pcm[i + j] / 32768.0f;
            e += (double)(x * x);
        }
        e /= (double)win;
        work_f[count++] = (float)e;
        sum += e;
    }
    if (count < 4)
        return 0;
    mean = (float)(sum / (double)count);
    thr_abs = mean * 0.25f;
    if (thr_abs < 2e-5f)
        thr_abs = 2e-5f;
    thr_flux = mean * 0.8f;
    if (thr_flux < thr_abs * 2.0f)
        thr_flux = thr_abs * 2.0f;
    prev = work_f[0];
    for (i = 0; i < count; i++) {
        float d = work_f[i] - prev;
        int hit = 0;
        if (armed && work_f[i] > thr_abs)
            hit = 1; /* rise from silence / low energy */
        if (i > 0 && d > thr_flux * 0.25f && work_f[i] > thr_abs)
            hit = 1;
        if (hit) {
            uint32_t fr = i * hop;
            if (n == 0 || fr >= out[n - 1].frame + (b->rate / 20)) { /* 50 ms min */
                if (n < cap) {
                    out[n].frame = fr;
                    out[n].energy = work_f[i];
                    n++;
                }
            }
            armed = 0;
        }
        if (work_f[i] < thr_abs * 0.35f)
            armed = 1;
        prev = work_f[i];
    }
    /* Sustained tone with no re-trigger: still probe once near the loudest frame. */
    if (n == 0 && mean > 1e-5f) {
        uint32_t best = 0;
        float best_e = work_f[0];
        for (i = 1; i < count; i++) {
            if (work_f[i] > best_e) {
                best_e = work_f[i];
                best = i;
            }
        }
        out[0].frame = best * hop;
        out[0].energy = best_e;
        n = 1;
    }
    return n;
}

/* Absolute difference YIN, fixed 46 ms window capped at 2048. */
static float yin_pitch(const int16_t *pcm, uint32_t frames, uint32_t rate, uint32_t at, float *conf)
{
    uint32_t w = rate / 22; /* ~45 ms */
    uint32_t tau, i, tau_min, tau_max, best = 0;
    float best_v = 1.0f, running = 0.0f;
    if (w > 2048)
        w = 2048;
    if (w < 64)
        w = 64;
    if (at + w * 2 >= frames) {
        if (frames > at + 128)
            w = (frames - at) / 2;
        else {
            *conf = 0.0f;
            return 0.0f;
        }
        if (w < 64) {
            *conf = 0.0f;
            return 0.0f;
        }
    }
    tau_min = rate / 1200; /* ~1200 Hz */
    if (tau_min < 2)
        tau_min = 2;
    tau_max = rate / 55; /* ~55 Hz */
    if (tau_max >= w)
        tau_max = w - 1;
    yin_buf[0] = 1.0f;
    for (tau = 1; tau < w; tau++) {
        float s = 0.0f;
        for (i = 0; i < w; i++) {
            float d = (float)pcm[at + i] - (float)pcm[at + i + tau];
            s += d * d;
        }
        running += s;
        yin_buf[tau] = running > 0.0f ? (s * (float)tau / running) : 1.0f;
    }
    for (tau = tau_min; tau < tau_max; tau++) {
        if (yin_buf[tau] < 0.20f && yin_buf[tau] < yin_buf[tau - 1] && yin_buf[tau] <= yin_buf[tau + 1]) {
            best = tau;
            best_v = yin_buf[tau];
            break;
        }
        if (yin_buf[tau] < best_v) {
            best_v = yin_buf[tau];
            best = tau;
        }
    }
    if (best == 0 || best_v > 0.45f) {
        *conf = 0.0f;
        return 0.0f;
    }
    *conf = 1.0f - best_v;
    return (float)rate / (float)best;
}

static uint8_t hz_to_midi(float hz)
{
    double m;
    if (hz < 20.0f || hz > 5000.0f)
        return 0;
    m = 69.0 + 12.0 * log(hz / 440.0) / log(2.0);
    if (m < 0.0)
        return 0;
    if (m > 127.0)
        return 127;
    return (uint8_t)(m + 0.5);
}

static uint8_t energy_to_vel(float e)
{
    float v = sqrtf(e) * 800.0f;
    if (v < 1.0f)
        v = 1.0f;
    if (v > 127.0f)
        v = 127.0f;
    return (uint8_t)v;
}

static uint32_t segment_notes(const pcm_buf *b, const onset *ons, uint32_t non, note *out, uint32_t cap)
{
    uint32_t i, n = 0;
    for (i = 0; i < non && n < cap; i++) {
        float conf = 0.0f, hz;
        uint32_t end = (i + 1 < non) ? ons[i + 1].frame : b->frames;
        uint32_t probe = ons[i].frame + (b->rate / 200);
        if (end > ons[i].frame + b->rate / 3)
            end = ons[i].frame + b->rate / 3;
        if (probe + 128 >= b->frames)
            continue;
        if (probe + (b->rate / 22) * 2 >= b->frames)
            probe = ons[i].frame;
        hz = yin_pitch(b->pcm, b->frames, b->rate, probe, &conf);
        if (conf < 0.50f || hz <= 0.0f)
            continue;
        out[n].onset_frame = ons[i].frame;
        out[n].end_frame = (i + 1 < non) ? ons[i + 1].frame : (ons[i].frame + b->rate / 4);
        if (out[n].end_frame <= out[n].onset_frame)
            out[n].end_frame = out[n].onset_frame + b->rate / 16;
        out[n].freq_hz = hz;
        out[n].conf = conf;
        out[n].midi = hz_to_midi(hz);
        out[n].velocity = energy_to_vel(ons[i].energy);
        if (out[n].midi)
            n++;
    }
    return n;
}

/* Map source seconds into pattern steps at project BPM using GEN_TPS portable ticks. */
static uint32_t map_events(const note *notes, uint32_t nn, uint32_t rate, float bpm, uint32_t steps,
                           gen_like *out, uint32_t cap)
{
    uint32_t i, n = 0;
    double sec_per_step = 60.0 / (double)bpm;
    double ticks_per_sec = (double)GEN_TPS / sec_per_step;
    uint32_t max_tick = steps * GEN_TPS;
    for (i = 0; i < nn && n < cap; i++) {
        double t0 = (double)notes[i].onset_frame / (double)rate;
        double t1 = (double)notes[i].end_frame / (double)rate;
        uint32_t tick = (uint32_t)(t0 * ticks_per_sec + 0.5);
        uint32_t dur = (uint32_t)((t1 - t0) * ticks_per_sec + 0.5);
        tick = (tick / GEN_TPS) * GEN_TPS; /* quantize to step for A0 demo */
        if (dur < GEN_TPS / 4)
            dur = GEN_TPS / 4;
        if (tick >= max_tick)
            continue;
        if (tick + dur > max_tick)
            dur = max_tick - tick;
        out[n].tick = tick;
        out[n].note = notes[i].midi;
        out[n].velocity = notes[i].velocity;
        out[n].duration = dur;
        n++;
    }
    return n;
}

static double now_ms(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec * 1000.0 + (double)ts.tv_nsec / 1.0e6;
}

int main(int argc, char **argv)
{
    pcm_buf buf;
    onset ons[MAX_ONSETS];
    note notes[MAX_NOTES];
    gen_like ev[MAX_NOTES];
    uint32_t non, nn, ne, i;
    double t0, t1;
    float bpm = 120.0f;
    uint32_t steps = 16;
    int rc;
    const char *path;
    if (argc < 2) {
        fprintf(stderr, "usage: %s file.wav [bpm] [steps]\n", argv[0]);
        return 2;
    }
    path = argv[1];
    if (argc >= 3)
        bpm = (float)atof(argv[2]);
    if (argc >= 4)
        steps = (uint32_t)atoi(argv[3]);
    if (steps != 16 && steps != 32 && steps != 64)
        steps = 16;
    rc = read_wav(path, &buf);
    if (rc) {
        fprintf(stderr, "read_wav %s failed (%d)\n", path, rc);
        return 1;
    }
    t0 = now_ms();
    non = detect_onsets(&buf, ons, MAX_ONSETS);
    nn = segment_notes(&buf, ons, non, notes, MAX_NOTES);
    ne = map_events(notes, nn, buf.rate, bpm, steps, ev, MAX_NOTES);
    t1 = now_ms();
    printf("file %s frames %u rate %u ch_in %u\n", path, buf.frames, buf.rate, buf.channels_in);
    printf("onsets %u notes %u events %u runtime_ms %.2f work_bytes %zu\n", non, nn, ne, t1 - t0,
           sizeof work_f + sizeof yin_buf);
    for (i = 0; i < nn; i++)
        printf("note %u midi %u hz %.2f conf %.2f vel %u frame %u..%u\n", i, notes[i].midi, notes[i].freq_hz,
               notes[i].conf, notes[i].velocity, notes[i].onset_frame, notes[i].end_frame);
    for (i = 0; i < ne; i++)
        printf("event %u tick %u note %u vel %u dur %u step %u\n", i, ev[i].tick, ev[i].note, ev[i].velocity,
               ev[i].duration, ev[i].tick / GEN_TPS);
    free(buf.pcm);
    return 0;
}
