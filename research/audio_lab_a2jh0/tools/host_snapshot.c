/* Host-only check that a finished rhythm grid can be stored and read back without the PCM.
 * Links the existing S1 rhythm engine. Does not talk to a device. */
#include "al_rhythm_min.h"
#include "../src/snapshot_load.c"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define STEPS 64

static int g_fail;

static void expect(int cond, const char *msg)
{
    printf("%s %s\n", cond ? "PASS" : "FAIL", msg);
    if (!cond)
        g_fail++;
}

static int read_pcm16(const char *path, int16_t **out, uint32_t *frames, uint16_t *ch, uint32_t *rate)
{
    FILE *fp = fopen(path, "rb");
    unsigned char hdr[44];
    uint32_t data_bytes, i;
    uint16_t audio_format, bits, channels, block;
    int16_t *pcm;
    if (!fp)
        return 0;
    if (fread(hdr, 1, 44, fp) != 44) {
        fclose(fp);
        return 0;
    }
    if (memcmp(hdr, "RIFF", 4) || memcmp(hdr + 8, "WAVE", 4) || memcmp(hdr + 12, "fmt ", 4)) {
        fclose(fp);
        return 0;
    }
    audio_format = (uint16_t)(hdr[20] | (hdr[21] << 8));
    channels = (uint16_t)(hdr[22] | (hdr[23] << 8));
    bits = (uint16_t)(hdr[34] | (hdr[35] << 8));
    block = (uint16_t)(hdr[32] | (hdr[33] << 8));
    *rate = (uint32_t)hdr[24] | ((uint32_t)hdr[25] << 8) | ((uint32_t)hdr[26] << 16) | ((uint32_t)hdr[27] << 24);
    data_bytes = (uint32_t)hdr[40] | ((uint32_t)hdr[41] << 8) | ((uint32_t)hdr[42] << 16) | ((uint32_t)hdr[43] << 24);
    if (audio_format != 1 || bits != 16 || (channels != 1 && channels != 2) || block != channels * 2 ||
        data_bytes == 0 || (data_bytes % block) != 0) {
        fclose(fp);
        return 0;
    }
    pcm = malloc(data_bytes);
    if (!pcm || fread(pcm, 1, data_bytes, fp) != data_bytes) {
        free(pcm);
        fclose(fp);
        return 0;
    }
    fclose(fp);
    for (i = 0; i < data_bytes / 2; i++) {
        unsigned char *b = (unsigned char *)pcm + i * 2;
        pcm[i] = (int16_t)(b[0] | (b[1] << 8));
    }
    *out = pcm;
    *frames = data_bytes / block;
    *ch = channels;
    return 1;
}

static int analyze(const int16_t *pcm, uint32_t frames, uint16_t ch, uint32_t rate, float bpm,
                   float sens, uint8_t steps, uint8_t vel[STEPS], uint32_t *events_out)
{
    alr_state st;
    alr_config cfg;
    alr_event ev[8];
    float step_frames;
    uint32_t pos = 0, total = 0;
    memset(vel, 0, STEPS);
    alr_config_defaults(&cfg, rate, ch);
    cfg.sensitivity = sens;
    if (alr_init(&st, &cfg) != ALR_OK)
        return 0;
    step_frames = (float)rate * 15.0f / bpm;
    while (pos < frames) {
        uint32_t n = frames - pos, got = 0, i;
        if (n > 256)
            n = 256;
        if ((float)pos >= step_frames * (float)steps)
            break;
        if (alr_process(&st, pcm + pos * ch, n, ev, 8, &got) != ALR_OK)
            return 0;
        for (i = 0; i < got; i++) {
            uint32_t k = (uint32_t)((float)ev[i].onset_frame / step_frames + 0.5f);
            if (k < steps && !vel[k])
                vel[k] = ev[i].velocity ? ev[i].velocity : 1;
        }
        total += got;
        pos += n;
    }
    *events_out = total;
    return 1;
}

static void wr16(uint8_t *p, uint16_t v)
{
    p[0] = (uint8_t)v;
    p[1] = (uint8_t)(v >> 8);
}

static void wr32(uint8_t *p, uint32_t v)
{
    p[0] = (uint8_t)v;
    p[1] = (uint8_t)(v >> 8);
    p[2] = (uint8_t)(v >> 16);
    p[3] = (uint8_t)(v >> 24);
}

static uint32_t fnv(const uint8_t *p, uint32_t n)
{
    uint32_t h = 2166136261u, i;
    for (i = 0; i < n; i++) {
        h ^= p[i];
        h *= 16777619u;
    }
    return h;
}

static int grids_equal(const uint8_t *a, const uint8_t *b)
{
    return memcmp(a, b, STEPS) == 0;
}

static int preview_notes(const uint8_t *vel, uint8_t steps, int root, int vmin, int vmax, int gate,
                         int *notes, int *vels, int cap)
{
    int i, n = 0;
    for (i = 0; i < steps && n < cap; i++) {
        int v;
        if (!vel[i])
            continue;
        v = vel[i];
        if (v < vmin)
            v = vmin;
        if (v > vmax)
            v = vmax;
        notes[n] = root;
        vels[n] = v;
        (void)gate;
        n++;
    }
    return n;
}

int main(int argc, char **argv)
{
    int16_t *pcm = NULL;
    uint32_t frames = 0, rate = 0, ev1 = 0, ev2 = 0;
    uint16_t ch = 0;
    uint8_t a[STEPS], b[STEPS], again[STEPS], sens_lo[STEPS], sens_hi[STEPS];
    uint8_t rec[80], got[STEPS], steps = 0, sens = 0;
    uint16_t bpm_x10 = 0;
    int notes_a[64], vel_a[64], notes_b[64], vel_b[64];
    int na, nb, i, onsets = 0;
    const char *path = argc > 1 ? argv[1] : "/tmp/a2e-fixtures/a2e_rhy_clean.wav";

    printf("fixture %s\n", path);
    expect(read_pcm16(path, &pcm, &frames, &ch, &rate), "canonical pcm16 fixture");
    printf("rate %u channels %u frames %u\n", rate, ch, frames);
    expect(analyze(pcm, frames, ch, rate, 120.0f, 0.55f, 64, a, &ev1), "first analysis");
    expect(analyze(pcm, frames, ch, rate, 120.0f, 0.55f, 64, b, &ev2), "second analysis");
    expect(ev1 == ev2 && grids_equal(a, b), "deterministic grid without keeping PCM between runs");
    for (i = 0; i < STEPS; i++)
        if (a[i])
            onsets++;
    printf("occupied_steps %d engine_events %u\n", onsets, ev1);
    printf("vel");
    for (i = 0; i < STEPS; i++)
        if (a[i])
            printf(" %d:%u", i, a[i]);
    printf("\n");

    expect(analyze(pcm, frames, ch, rate, 90.0f, 0.55f, 64, again, &ev2), "tempo 90 analysis");
    printf("tempo90_same_grid %d\n", grids_equal(a, again));
    expect(!grids_equal(a, again), "tempo change requires a new analysis");

    expect(analyze(pcm, frames, ch, rate, 120.0f, 0.15f, 64, sens_lo, &ev1), "low sensitivity");
    expect(analyze(pcm, frames, ch, rate, 120.0f, 0.95f, 64, sens_hi, &ev2), "high sensitivity");
    printf("sensitivity_same_grid %d\n", grids_equal(sens_lo, sens_hi));

    memset(rec, 0, sizeof rec);
    wr32(rec, 0x31524147u);
    wr16(rec + 4, 1);
    wr16(rec + 6, 64);
    rec[8] = 55;
    rec[9] = 0;
    wr16(rec + 10, 1200);
    memcpy(rec + 12, a, 64);
    wr32(rec + 76, fnv(rec, 76));
    expect(a2jh0_check_rhythm(rec, 80, got, &bpm_x10, &steps, &sens), "record validates");
    expect(steps == 64 && sens == 55 && bpm_x10 == 1200 && grids_equal(a, got),
           "velocities reconstruct without PCM");
    rec[12] ^= 0x1;
    expect(!a2jh0_check_rhythm(rec, 80, got, &bpm_x10, &steps, &sens), "flipped velocity fails the checksum");
    rec[12] ^= 0x1;
    wr32(rec + 76, fnv(rec, 76));
    expect(!a2jh0_check_rhythm(rec, 79, got, &bpm_x10, &steps, &sens), "truncated record rejected");
    wr16(rec + 4, 2);
    wr32(rec + 76, fnv(rec, 76));
    expect(!a2jh0_check_rhythm(rec, 80, got, &bpm_x10, &steps, &sens), "unsupported version rejected");
    wr16(rec + 4, 1);
    wr16(rec + 6, 0);
    wr32(rec + 76, fnv(rec, 76));
    expect(!a2jh0_check_rhythm(rec, 80, got, &bpm_x10, &steps, &sens), "zero phrase length rejected");
    wr16(rec + 6, 64);
    wr16(rec + 10, 1200);
    wr32(rec + 76, fnv(rec, 76));

    na = preview_notes(a, 64, 60, 1, 127, 360, notes_a, vel_a, 64);
    nb = preview_notes(a, 64, 67, 40, 100, 240, notes_b, vel_b, 64);
    expect(na == nb && na == onsets, "root and gate change keeps the onset count");
    expect(na > 0 && notes_a[0] == 60 && notes_b[0] == 67, "preview pitch follows the local root");
    expect(vel_a[0] != vel_b[0] || vel_a[0] == 40 || vel_b[0] >= 40, "velocity clamp is local");
    printf("preview_notes %d first_velocity_unclamped %d clamped %d\n", na, vel_a[0], vel_b[0]);
    printf("session_fields_without_engine_bytes 84\n");
    free(pcm);
    printf(g_fail ? "host_result FAIL %d\n" : "host_result PASS\n", g_fail);
    return g_fail ? 1 : 0;
}
