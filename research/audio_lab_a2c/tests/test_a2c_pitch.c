#include "al_pitch_min.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int fail;
#define CHECK(c)                                                                                   \
    do {                                                                                           \
        if (!(c)) {                                                                                \
            fprintf(stderr, "FAIL %s:%d: %s\n", __FILE__, __LINE__, #c);                            \
            fail = 1;                                                                              \
        }                                                                                          \
    } while (0)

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
    if (!x) {
        fclose(f);
        return NULL;
    }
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

static void run_bass(void)
{
    uint32_t n = 0, nr, nh = 0, pos = 0, chunk = 1024;
    int16_t *x;
    uint32_t ro[16];
    uint8_t rm[16];
    alp_note notes[32];
    alp_config cfg;
    alp_state st;
    float f1;
    uint32_t tol = (uint32_t)(0.100f * 44100.0f); /* 100 ms onset for compact pitch probe */
    uint32_t got;
    x = load_raw("fixtures/bass_clean.raw", &n);
    CHECK(x != NULL);
    nr = load_notes("fixtures/bass_clean_notes.txt", ro, rm, 16);
    CHECK(nr == 4);
    alp_config_bass_defaults(&cfg, 44100);
    CHECK(cfg.min_hz <= 32.703f + 0.01f); /* preserves MIDI 24 band */
    CHECK(alp_init(&st, &cfg) == ALP_OK);
    CHECK(alp_state_bytes() == sizeof(alp_state));
    /* Ring + state must be << A1 41280 */
    CHECK(alp_state_bytes() < 4096);
    while (pos < n) {
        uint32_t take = n - pos;
        got = 0;
        if (take > chunk)
            take = chunk;
        CHECK(alp_process(&st, x + pos, take, notes + nh, 32 - nh, &got) == ALP_OK);
        nh += got;
        pos += take;
    }
    got = 0;
    CHECK(alp_finish(&st, notes + nh, 32 - nh, &got) == ALP_OK);
    nh += got;
    f1 = note_f1(ro, rm, nr, notes, nh, tol);
    printf("bass_clean: ref=%u hyp=%u F1=%.4f\n", nr, nh, f1);
    for (got = 0; got < nh; got++)
        printf("  note midi=%u onset=%u conf=%.2f hz=%.1f\n", notes[got].midi, notes[got].onset_frame,
               notes[got].conf, notes[got].freq_hz);
    /* Development fixture gate — report loss vs A1; require useful bass F1 */
    CHECK(f1 >= 0.75f);
    free(x);
}

int main(void)
{
    run_bass();
    if (fail) {
        fprintf(stderr, "pitch tests FAILED\n");
        return 1;
    }
    printf("pitch tests OK\n");
    return 0;
}
