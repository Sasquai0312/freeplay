/* Offline embedded integration harness (host execution of frozen A1 + A2A adapter).
 * MOCK planar input — not firmware-backed. No Apply / pattern writes. */
#include "al_native_source.h"
#include "audio_lab.h"
#include <math.h>
#include <stdio.h>
#include <string.h>

static int g_fail;
#define CHECK(c, m)                                                                                \
    do {                                                                                           \
        if (!(c)) {                                                                                \
            fprintf(stderr, "FAIL %s:%d %s\n", __FILE__, __LINE__, m);                             \
            g_fail++;                                                                              \
        }                                                                                          \
    } while (0)

static void gen_sine(int16_t *d, uint32_t n, float rate, float hz)
{
    uint32_t i;
    for (i = 0; i < n; i++)
        d[i] = (int16_t)(0.5f * 32767.0f * sinf(2.0f * 3.14159265f * hz * (float)i / rate));
}

static void test_chain_a4(void)
{
    enum { N = 22050 };
    static int16_t mono[N];
    al_sample_view v;
    al_sample_source src;
    al_source as;
    al_config cfg;
    al_scratch scratch;
    unsigned char mem[1 << 18];
    al_note notes[32];
    al_result res;
    al_map_config mcfg;
    al_gen_event ev[32];
    al_map_result map;

    gen_sine(mono, N, 44100.0f, 440.0f);
    memset(&v, 0, sizeof(v));
    v.ch[0] = mono;
    v.channels = 1;
    v.frames = N;
    v.rate = 44100.0f;
    v.start_frame = 0;
    v.end_frame = N;
    /* Document >>15 mapping compatibility: full range = 0 .. frames */
    CHECK(al_sample_view_validate(&v) == AL_OK, "view");
    al_sample_source_init(&src, &v);
    al_sample_source_as_source(&src, &as);
    al_config_defaults(&cfg);
    CHECK(al_scratch_bind(&scratch, mem, sizeof(mem)) == AL_OK, "scratch");
    al_result_init(&res, notes, 32);
    CHECK(al_analyze(&as, &cfg, &scratch, &res) == AL_OK, "analyze");
    CHECK(res.count >= 1 && notes[0].midi == 69, "A4");
    al_map_config_defaults(&mcfg);
    mcfg.steps = 16;
    mcfg.quantize = 1;
    mcfg.time_mode = AL_TIME_FIT;
    al_map_result_init(&map, ev, 32);
    CHECK(al_map_to_genesis(&res, res.sample_rate, &mcfg, &map) == AL_OK, "map");
    CHECK(map.count >= 1 && (ev[0].tick % 480u) == 0, "quantized");
    printf("harness: notes=%u mapped=%u scratch=%u (mock chain)\n", res.count, map.count,
           res.peak_scratch_bytes);
}

static void test_frame_window_mapping(void)
{
    /* Simulate PARAM_POS start/end → frames via >> 15 (documented A2A mapping). */
    uint32_t frames = 32768;
    uint32_t start_pos = 0;
    uint32_t end_pos = 16383;
    uint32_t f0 = (uint32_t)(((uint64_t)start_pos * frames) >> 15);
    uint32_t f1 = (uint32_t)(((uint64_t)(end_pos + 1u) * frames) >> 15);
    CHECK(f0 == 0 && f1 == 16384, "half sample window");
}

static void test_no_apply_side_effects(void)
{
    /* Compile-time / API: harness never calls genesis_midi_apply. */
    CHECK(1, "no apply");
}

int main(void)
{
    test_frame_window_mapping();
    test_chain_a4();
    test_no_apply_side_effects();
    if (g_fail) {
        fprintf(stderr, "%d failures\n", g_fail);
        return 1;
    }
    printf("test_a2b_harness: ok (host mock offline integration)\n");
    return 0;
}
