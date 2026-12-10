#include "al_rhythm_min.h"
#include <math.h>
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

static uint32_t load_onsets(const char *path, uint32_t *out, uint32_t cap)
{
    FILE *f = fopen(path, "r");
    uint32_t n = 0, v;
    if (!f)
        return 0;
    while (n < cap && fscanf(f, "%u", &v) == 1)
        out[n++] = v;
    fclose(f);
    return n;
}

static float f1_onsets(const uint32_t *ref, uint32_t nr, const alr_event *hyp, uint32_t nh,
                       uint32_t tol)
{
    uint32_t i, j, tp = 0;
    uint8_t *used;
    float prec, rec;
    if (!nr && !nh)
        return 1.0f;
    used = calloc(nh ? nh : 1, 1);
    for (i = 0; i < nr; i++) {
        for (j = 0; j < nh; j++) {
            uint32_t d;
            if (used[j])
                continue;
            d = ref[i] > hyp[j].onset_frame ? ref[i] - hyp[j].onset_frame
                                            : hyp[j].onset_frame - ref[i];
            if (d <= tol) {
                used[j] = 1;
                tp++;
                break;
            }
        }
    }
    free(used);
    prec = nh ? (float)tp / (float)nh : 0.0f;
    rec = nr ? (float)tp / (float)nr : 0.0f;
    if (prec + rec < 1e-9f)
        return 0.0f;
    return 2.0f * prec * rec / (prec + rec);
}

static void run_file(const char *raw, const char *ons, float need_f1, int challenging)
{
    uint32_t n = 0, nr, nh = 0, chunk = 512, pos = 0;
    int16_t *x;
    uint32_t ref[64];
    alr_event ev[128];
    alr_config cfg;
    alr_state st;
    float f1;
    uint32_t tol = (uint32_t)(0.020f * 44100.0f + 0.5f);
    x = load_raw(raw, &n);
    CHECK(x != NULL);
    nr = load_onsets(ons, ref, 64);
    CHECK(nr > 0);
    alr_config_defaults(&cfg, 44100, 1);
    if (challenging)
        cfg.sensitivity = 0.72f;
    CHECK(alr_init(&st, &cfg) == ALR_OK);
    while (pos < n) {
        uint32_t take = n - pos;
        uint32_t got = 0;
        if (take > chunk)
            take = chunk;
        CHECK(alr_process(&st, x + pos, take, ev + nh, 128 - nh, &got) == ALR_OK);
        nh += got;
        pos += take;
    }
    f1 = f1_onsets(ref, nr, ev, nh, tol);
    printf("%s: ref=%u hyp=%u F1=%.4f (tol=%u frames)%s\n", raw, nr, nh, f1, tol,
           challenging ? " [challenging]" : "");
    if (!challenging)
        CHECK(f1 >= need_f1);
    free(x);
}

int main(void)
{
    CHECK(alr_state_bytes() == sizeof(alr_state));
    CHECK(alr_state_bytes() < 256); /* must be tiny vs A1 scratch */
    run_file("fixtures/rhythm_clean.raw", "fixtures/rhythm_clean_onsets.txt", 0.95f, 0);
    run_file("fixtures/rhythm_hard.raw", "fixtures/rhythm_hard_onsets.txt", 0.0f, 1);
    if (fail) {
        fprintf(stderr, "rhythm tests FAILED\n");
        return 1;
    }
    printf("rhythm tests OK\n");
    return 0;
}
