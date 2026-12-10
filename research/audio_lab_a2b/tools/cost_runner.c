/* Host computational cost characterization — NOT device timing. */
#define _POSIX_C_SOURCE 200809L
#include "audio_lab.h"
#include <math.h>
#include <stdio.h>
#include <string.h>
#include <time.h>

static double now_ms(void)
{
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1000.0 + t.tv_nsec / 1e6;
}

static void fill_sine(int16_t *d, uint32_t n, float rate, float hz)
{
    uint32_t i;
    for (i = 0; i < n; i++)
        d[i] = (int16_t)(0.5f * 32767.0f * sinf(2.0f * 3.14159265f * hz * (float)i / rate));
}

static void fill_clicks(int16_t *d, uint32_t n, float rate, float bpm)
{
    uint32_t i, period = (uint32_t)(rate * 60.0f / bpm);
    memset(d, 0, n * sizeof(int16_t));
    for (i = 0; i + 64 < n; i += period) {
        uint32_t j;
        for (j = 0; j < 64; j++)
            d[i + j] = (int16_t)(20000 - (int)j * 300);
    }
}

static void bench(const char *name, int16_t *pcm, uint32_t n, float rate, al_mode mode)
{
    al_mem_source mem;
    al_source src;
    al_config cfg;
    al_scratch scratch;
    static unsigned char smem[1 << 18];
    al_note notes[AL_NOTES_MAX];
    al_result res;
    double t0, t1;
    al_mem_source_init(&mem, pcm, n, (uint32_t)rate, 1);
    al_mem_source_as_source(&mem, &src);
    al_config_defaults(&cfg);
    cfg.mode = mode;
    al_scratch_bind(&scratch, smem, sizeof(smem));
    al_result_init(&res, notes, AL_NOTES_MAX);
    t0 = now_ms();
    al_analyze(&src, &cfg, &scratch, &res);
    t1 = now_ms();
    printf("%-28s frames=%u rate=%.0f notes=%u host_ms=%.2f us_per_frame=%.3f\n", name, n, (double)rate,
           res.count, t1 - t0, (t1 - t0) * 1000.0 / (n ? n : 1));
}

int main(void)
{
    static int16_t buf[44100 * 16];
    printf("HOST computational cost (x86_64). Physical Play+ timing: UNKNOWN.\n");

    fill_clicks(buf, 44100, 44100.0f, 120.0f);
    bench("1s_percussion_rhythm", buf, 44100, 44100.0f, AL_MODE_RHYTHM);

    fill_sine(buf, 44100 * 4, 44100.0f, 82.41f);
    bench("4s_bass_E2_melody", buf, 44100 * 4, 44100.0f, AL_MODE_MELODY);

    fill_sine(buf, 44100 * 8, 44100.0f, 261.63f);
    bench("8s_melody_C4", buf, 44100 * 8, 44100.0f, AL_MODE_MELODY);

    fill_sine(buf, 44100 * 16, 44100.0f, 110.0f);
    bench("16s_loop_A2", buf, 44100 * 16, 44100.0f, AL_MODE_MELODY);

    fill_sine(buf, 44100 * 2, 44100.0f, 32.7f);
    bench("2s_low_C1_sustained", buf, 44100 * 2, 44100.0f, AL_MODE_MELODY);

    fill_clicks(buf, 44100 * 2, 44100.0f, 240.0f);
    bench("2s_dense_transients", buf, 44100 * 2, 44100.0f, AL_MODE_RHYTHM);

    {
        float work[2048], x[2048], f, c;
        uint32_t i;
        double t0, t1;
        for (i = 0; i < 2048; i++)
            x[i] = 0.5f * sinf(2.0f * 3.14159265f * 110.0f * (float)i / 44100.0f);
        t0 = now_ms();
        for (i = 0; i < 200; i++)
            al_pitch_yin(x, 2048, 44100.0f, 40.0f, 800.0f, &f, &c, work);
        t1 = now_ms();
        printf("%-28s iters=200 window=2048 host_ms=%.2f ms_per_call=%.3f\n", "yin_microbench", t1 - t0,
               (t1 - t0) / 200.0);
    }
    return 0;
}
