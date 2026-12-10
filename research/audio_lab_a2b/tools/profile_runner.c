/* Resource profile experiments — config-only; frozen A1 code unchanged. */
#define _POSIX_C_SOURCE 200809L
#include "audio_lab.h"
#include <math.h>
#include <stdio.h>
#include <string.h>
#include <time.h>

enum { FRAMES = 44100 * 4 };

static int16_t pcm[FRAMES];

static void fill_bass(void)
{
    uint32_t i;
    for (i = 0; i < FRAMES; i++) {
        float t = (float)i / 44100.0f;
        float hz = 82.41f; /* E2 */
        pcm[i] = (int16_t)(0.45f * 32767.0f * sinf(2.0f * 3.14159265f * hz * t));
    }
}

static void run_profile(const char *name, al_config *cfg)
{
    al_mem_source mem;
    al_source src;
    al_scratch scratch;
    static unsigned char scratch_mem[1 << 18];
    al_note notes[AL_NOTES_MAX];
    al_result res;
    struct timespec t0, t1;
    double ms;
    al_mem_source_init(&mem, pcm, FRAMES, 44100, 1);
    al_mem_source_as_source(&mem, &src);
    al_scratch_bind(&scratch, scratch_mem, sizeof(scratch_mem));
    al_result_init(&res, notes, cfg->max_notes ? cfg->max_notes : AL_NOTES_MAX);
    if (res.capacity > cfg->max_notes && cfg->max_notes)
        res.capacity = cfg->max_notes;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    if (al_analyze(&src, cfg, &scratch, &res) != AL_OK) {
        printf("PROFILE %s FAIL\n", name);
        return;
    }
    clock_gettime(CLOCK_MONOTONIC, &t1);
    ms = (t1.tv_sec - t0.tv_sec) * 1000.0 + (t1.tv_nsec - t0.tv_nsec) / 1e6;
    printf("PROFILE %s\n", name);
    printf("  window=%u hop=%u min_hz=%.2f max_hz=%.2f max_notes=%u\n", cfg->window, cfg->hop,
           (double)cfg->min_hz, (double)cfg->max_hz, cfg->max_notes);
    printf("  notes=%u frames=%u scratch_bytes=%u host_ms=%.2f\n", res.count, res.frames_processed,
           res.peak_scratch_bytes, ms);
    printf("  pitch_range_intent=[%.1f,%.1f]Hz max_duration_s=%.1f (input)\n", (double)cfg->min_hz,
           (double)cfg->max_hz, FRAMES / 44100.0);
    printf("  NOTE: scratch_bytes reflects compiled AL_WINDOW_MAX binding, not dynamic window cut\n");
}

int main(void)
{
    al_config ref, low, high;
    fill_bass();

    al_config_defaults(&ref);
    ref.max_notes = 256;
    run_profile("reference_a1_default", &ref);

    al_config_defaults(&low);
    low.window = 2048;
    low.hop = 512;
    low.min_hz = 55.0f; /* still covers bass C#1+; documents trade vs C1 */
    low.max_notes = 64;
    low.pitch_conf_min = 0.78f;
    run_profile("low_memory_config", &low);

    al_config_defaults(&high);
    high.window = 4096;
    high.hop = 256;
    high.min_hz = 32.703f;
    high.max_notes = 256;
    high.pitch_conf_min = 0.70f;
    run_profile("high_accuracy_config", &high);

    printf("CODE_SIZE note: Thumb -Oz core ~5686 B text (A2A); profiles share same code path\n");
    printf("HOST_ONLY timings — not Play+ runtime\n");
    return 0;
}
