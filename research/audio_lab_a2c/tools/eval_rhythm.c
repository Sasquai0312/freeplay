#include "al_rhythm_min.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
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
    uint8_t *used = calloc(nh ? nh : 1, 1);
    float prec, rec;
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
    prec = nh ? (float)tp / (float)nh : 0.f;
    rec = nr ? (float)tp / (float)nr : 0.f;
    if (prec + rec < 1e-9f)
        return 0.f;
    return 2.f * prec * rec / (prec + rec);
}

static void eval_one(const char *raw, const char *ons, float sens)
{
    uint32_t n, nr, nh = 0, pos = 0, chunk = 256;
    int16_t *x = load_raw(raw, &n);
    uint32_t ref[64];
    alr_event ev[256];
    alr_config cfg;
    alr_state st;
    clock_t t0, t1;
    uint32_t tol = (uint32_t)(0.020f * 44100.f + 0.5f);
    nr = load_onsets(ons, ref, 64);
    alr_config_defaults(&cfg, 44100, 1);
    cfg.sensitivity = sens;
    alr_init(&st, &cfg);
    t0 = clock();
    while (pos < n) {
        uint32_t take = n - pos, got = 0;
        if (take > chunk)
            take = chunk;
        alr_process(&st, x + pos, take, ev + nh, 256 - nh, &got);
        nh += got;
        pos += take;
    }
    t1 = clock();
    printf("%s sens=%.2f F1=%.4f hyp=%u ref=%u cpu_ms=%.2f state=%zu\n", raw, sens,
           f1_onsets(ref, nr, ev, nh, tol), nh, nr, 1000.0 * (double)(t1 - t0) / CLOCKS_PER_SEC,
           alr_state_bytes());
    free(x);
}

int main(void)
{
    eval_one("fixtures/rhythm_clean.raw", "fixtures/rhythm_clean_onsets.txt", 0.55f);
    eval_one("fixtures/rhythm_hard.raw", "fixtures/rhythm_hard_onsets.txt", 0.55f);
    eval_one("fixtures/rhythm_hard.raw", "fixtures/rhythm_hard_onsets.txt", 0.72f);
    return 0;
}
