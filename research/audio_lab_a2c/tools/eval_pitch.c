#include "al_pitch_min.h"
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static int16_t *load_raw(const char *path, uint32_t *n)
{
    FILE *f = fopen(path, "rb");
    long sz;
    int16_t *x;
    if (!f)
        return NULL;
    fseek(f, 0, SEEK_END);
    sz = ftell(f);
    fseek(f, 0, SEEK_SET);
    *n = (uint32_t)(sz / 2);
    x = malloc(sz);
    fread(x, 1, (size_t)sz, f);
    fclose(f);
    return x;
}

static uint32_t load_notes(const char *path, uint32_t *onset, uint8_t *midi, uint32_t cap)
{
    FILE *f = fopen(path, "r");
    uint32_t n = 0, o, m;
    if (!f)
        return 0;
    while (n < cap && fscanf(f, "%u %u", &o, &m) == 2) {
        onset[n] = o;
        midi[n] = (uint8_t)m;
        n++;
    }
    fclose(f);
    return n;
}

static float note_f1(const uint32_t *ro, const uint8_t *rm, uint32_t nr, const alp_note *h,
                     uint32_t nh, uint32_t tol)
{
    uint32_t i, j, tp = 0;
    uint8_t *used = calloc(nh ? nh : 1, 1);
    float prec, rec;
    for (i = 0; i < nr; i++) {
        for (j = 0; j < nh; j++) {
            uint32_t d;
            if (used[j])
                continue;
            d = ro[i] > h[j].onset_frame ? ro[i] - h[j].onset_frame : h[j].onset_frame - ro[i];
            if (d <= tol && rm[i] == h[j].midi) {
                used[j] = 1;
                tp++;
                break;
            }
        }
    }
    free(used);
    prec = nh ? (float)tp / (float)nh : 0.f;
    rec = nr ? (float)tp / (float)nr : 0.f;
    if (prec + rec < 1e-9f)
        return 0.f;
    return 2.f * prec * rec / (prec + rec);
}

static void eval_one(const char *raw, const char *notes_path, int bass_profile)
{
    uint32_t n, nr, nh = 0, pos = 0;
    int16_t *x = load_raw(raw, &n);
    uint32_t ro[32];
    uint8_t rm[32];
    alp_note notes[64];
    alp_config cfg;
    alp_state st;
    clock_t t0, t1;
    uint32_t tol = (uint32_t)(0.050f * 44100.f);
    uint32_t got;
    nr = load_notes(notes_path, ro, rm, 32);
    if (bass_profile)
        alp_config_bass_defaults(&cfg, 44100);
    else {
        alp_config_bass_defaults(&cfg, 44100);
        cfg.min_hz = 80.f;
        cfg.max_hz = 500.f;
        cfg.downsample = 2;
        cfg.hop = 256;
    }
    alp_init(&st, &cfg);
    t0 = clock();
    while (pos < n) {
        uint32_t take = n - pos;
        got = 0;
        if (take > 1024)
            take = 1024;
        alp_process(&st, x + pos, take, notes + nh, 64 - nh, &got);
        nh += got;
        pos += take;
    }
    got = 0;
    alp_finish(&st, notes + nh, 64 - nh, &got);
    nh += got;
    t1 = clock();
    printf("%s F1=%.4f hyp=%u ref=%u state=%zu cpu_ms=%.2f profile=%s\n", raw,
           note_f1(ro, rm, nr, notes, nh, tol), nh, nr, alp_state_bytes(),
           1000.0 * (double)(t1 - t0) / CLOCKS_PER_SEC, bass_profile ? "bass" : "melody_probe");
    free(x);
}

int main(void)
{
    eval_one("fixtures/bass_clean.raw", "fixtures/bass_clean_notes.txt", 1);
    eval_one("fixtures/melody_mid.raw", "fixtures/melody_mid_notes.txt", 0);
    return 0;
}
