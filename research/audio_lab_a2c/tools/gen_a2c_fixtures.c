/* Synthetic development fixtures for A2C minimal engines (not A1 holdouts). */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif

static void write_raw(const char *path, const int16_t *x, uint32_t n)
{
    FILE *f = fopen(path, "wb");
    if (!f) {
        perror(path);
        exit(1);
    }
    fwrite(x, sizeof(int16_t), n, f);
    fclose(f);
}

static void write_onsets(const char *path, const uint32_t *frames, uint32_t n)
{
    FILE *f = fopen(path, "w");
    uint32_t i;
    if (!f) {
        perror(path);
        exit(1);
    }
    for (i = 0; i < n; i++)
        fprintf(f, "%u\n", frames[i]);
    fclose(f);
}

static void write_notes(const char *path, const uint32_t *onset, const uint8_t *midi, uint32_t n)
{
    FILE *f = fopen(path, "w");
    uint32_t i;
    if (!f) {
        perror(path);
        exit(1);
    }
    for (i = 0; i < n; i++)
        fprintf(f, "%u %u\n", onset[i], (unsigned)midi[i]);
    fclose(f);
}

static int16_t *alloc_silence(uint32_t n)
{
    int16_t *x = calloc(n, sizeof(int16_t));
    if (!x)
        exit(2);
    return x;
}

/* Clean kicks: short decaying noise bursts at given frames. */
static void make_clean_rhythm(const char *dir, uint32_t rate)
{
    uint32_t n = rate * 2; /* 2 s */
    uint32_t onsets[] = {rate / 4, rate / 2, (3 * rate) / 4, rate, (5 * rate) / 4, (3 * rate) / 2,
                         (7 * rate) / 4};
    uint32_t non = sizeof(onsets) / sizeof(onsets[0]);
    int16_t *x = alloc_silence(n);
    uint32_t i, o;
    char path[256];
    for (o = 0; o < non; o++) {
        for (i = 0; i < rate / 40; i++) { /* 25 ms burst */
            float env = expf(-(float)i / (float)(rate / 80));
            float noise = ((float)((i * 1103515245u + 12345u + o * 97u) & 0xffff) / 32768.0f) - 1.0f;
            float s = env * noise * 0.85f;
            int32_t v = (int32_t)lrintf(s * 30000.0f);
            uint32_t idx = onsets[o] + i;
            if (idx < n)
                x[idx] = (int16_t)v;
        }
    }
    snprintf(path, sizeof path, "%s/rhythm_clean.raw", dir);
    write_raw(path, x, n);
    snprintf(path, sizeof path, "%s/rhythm_clean_onsets.txt", dir);
    write_onsets(path, onsets, non);
    free(x);
}

/* Challenging: soft onsets + close spacing + quiet section. */
static void make_hard_rhythm(const char *dir, uint32_t rate)
{
    uint32_t n = rate * 2;
    uint32_t onsets[] = {rate / 5, rate / 5 + rate / 50, rate / 2, (3 * rate) / 4, rate + rate / 8};
    uint32_t non = sizeof(onsets) / sizeof(onsets[0]);
    float amps[] = {0.35f, 0.25f, 0.9f, 0.15f, 0.7f};
    int16_t *x = alloc_silence(n);
    uint32_t i, o;
    char path[256];
    for (i = 0; i < n; i++) {
        float hum = 0.02f * sinf(2.0f * (float)M_PI * 60.0f * (float)i / (float)rate);
        x[i] = (int16_t)lrintf(hum * 32767.0f);
    }
    for (o = 0; o < non; o++) {
        for (i = 0; i < rate / 60; i++) {
            float env = expf(-(float)i / (float)(rate / 100));
            float noise = ((float)((i * 1664525u + 1013904223u + o) & 0xffff) / 32768.0f) - 1.0f;
            float s = amps[o] * env * noise;
            int32_t v = (int32_t)x[onsets[o] + i] + (int32_t)lrintf(s * 30000.0f);
            if (v > 32767)
                v = 32767;
            if (v < -32768)
                v = -32768;
            if (onsets[o] + i < n)
                x[onsets[o] + i] = (int16_t)v;
        }
    }
    snprintf(path, sizeof path, "%s/rhythm_hard.raw", dir);
    write_raw(path, x, n);
    snprintf(path, sizeof path, "%s/rhythm_hard_onsets.txt", dir);
    write_onsets(path, onsets, non);
    free(x);
}

static void tone(int16_t *x, uint32_t n, uint32_t rate, uint32_t start, uint32_t dur, float hz,
                 float amp)
{
    uint32_t i;
    for (i = 0; i < dur && start + i < n; i++) {
        float env = 1.0f;
        if (i < rate / 100)
            env = (float)i / (float)(rate / 100);
        if (i + rate / 50 > dur)
            env *= (float)(dur - i) / (float)(rate / 50);
        float s = amp * env * sinf(2.0f * (float)M_PI * hz * (float)i / (float)rate);
        int32_t v = (int32_t)x[start + i] + (int32_t)lrintf(s * 30000.0f);
        if (v > 32767)
            v = 32767;
        if (v < -32768)
            v = -32768;
        x[start + i] = (int16_t)v;
    }
}

/* Bass profile: MIDI 24, 31, 36, 43 (~C1,G1,C2,G2). */
static void make_bass_clean(const char *dir, uint32_t rate)
{
    uint32_t n = rate * 4;
    uint32_t onset[] = {rate / 4, rate, (7 * rate) / 4, (11 * rate) / 4};
    uint8_t midi[] = {24, 31, 36, 43};
    float hz[] = {32.703f, 48.999f, 65.406f, 97.999f};
    uint32_t nn = 4;
    int16_t *x = alloc_silence(n);
    uint32_t o;
    char path[256];
    for (o = 0; o < nn; o++)
        tone(x, n, rate, onset[o], (3 * rate) / 5, hz[o], 0.7f);
    snprintf(path, sizeof path, "%s/bass_clean.raw", dir);
    write_raw(path, x, n);
    snprintf(path, sizeof path, "%s/bass_clean_notes.txt", dir);
    write_notes(path, onset, midi, nn);
    free(x);
}

static void make_melody_ref(const char *dir, uint32_t rate)
{
    /* Higher notes for pitch engine stress (outside bass profile claim). */
    uint32_t n = rate * 3;
    uint32_t onset[] = {rate / 5, rate, (9 * rate) / 5};
    uint8_t midi[] = {60, 64, 67};
    float hz[] = {261.63f, 329.63f, 392.00f};
    uint32_t nn = 3;
    int16_t *x = alloc_silence(n);
    uint32_t o;
    char path[256];
    for (o = 0; o < nn; o++)
        tone(x, n, rate, onset[o], rate / 2, hz[o], 0.55f);
    snprintf(path, sizeof path, "%s/melody_mid.raw", dir);
    write_raw(path, x, n);
    snprintf(path, sizeof path, "%s/melody_mid_notes.txt", dir);
    write_notes(path, onset, midi, nn);
    free(x);
}

int main(int argc, char **argv)
{
    const char *dir = argc > 1 ? argv[1] : "fixtures";
    uint32_t rate = 44100;
    make_clean_rhythm(dir, rate);
    make_hard_rhythm(dir, rate);
    make_bass_clean(dir, rate);
    make_melody_ref(dir, rate);
    printf("wrote A2C fixtures to %s @ %u Hz\n", dir, rate);
    return 0;
}
