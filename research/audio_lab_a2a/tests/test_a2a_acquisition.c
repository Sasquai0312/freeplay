/* A2A acquisition adapter tests.
 * MOCK / layout-compatible / host sequential only — not firmware-backed unless noted. */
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

static void fill_ramp(int16_t *d, uint32_t n, int16_t step)
{
    uint32_t i;
    int16_t v = -1000;
    for (i = 0; i < n; i++) {
        d[i] = v;
        v = (int16_t)(v + step);
    }
}

static void test_planar_identity(void)
{
    enum { N = 64 };
    int16_t L[N], R[N], buf[N * 2];
    al_sample_view v;
    al_sample_source src;
    al_source as;
    uint32_t got, i;
    fill_ramp(L, N, 3);
    fill_ramp(R, N, -5);
    memset(&v, 0, sizeof(v));
    v.ch[0] = L;
    v.ch[1] = R;
    v.channels = 2;
    v.frames = N;
    v.rate = 44100.0f;
    v.name = "stereo_ramp";
    CHECK(al_sample_view_validate(&v) == AL_OK, "validate stereo");
    al_sample_source_init(&src, &v);
    al_sample_source_as_source(&src, &as);
    got = N;
    CHECK(al_source_read(&as, buf, &got) == AL_OK && got == N, "read all");
    for (i = 0; i < N; i++) {
        CHECK(buf[i * 2] == L[i] && buf[i * 2 + 1] == R[i], "planar identity");
    }
    got = 8;
    CHECK(al_source_read(&as, buf, &got) == AL_OK && got == 0, "EOS");
}

static void test_start_end_window(void)
{
    enum { N = 100 };
    int16_t mono[N], buf[32];
    al_sample_view v;
    al_sample_source src;
    al_source as;
    uint32_t got;
    uint32_t i;
    for (i = 0; i < N; i++)
        mono[i] = (int16_t)i;
    memset(&v, 0, sizeof(v));
    v.ch[0] = mono;
    v.channels = 1;
    v.frames = N;
    v.rate = 48000.0f;
    v.start_frame = 10;
    v.end_frame = 20;
    al_sample_source_init(&src, &v);
    al_sample_source_as_source(&src, &as);
    got = 32;
    CHECK(al_source_read(&as, buf, &got) == AL_OK && got == 10, "window len");
    CHECK(buf[0] == 10 && buf[9] == 19, "window values");
}

static void test_invalidation(void)
{
    int16_t mono[8] = {1, 2, 3, 4, 5, 6, 7, 8};
    al_sample_view v;
    al_sample_source src;
    al_source as;
    int16_t buf[8];
    uint32_t got = 4;
    memset(&v, 0, sizeof(v));
    v.ch[0] = mono;
    v.channels = 1;
    v.frames = 8;
    v.rate = 22050.0f;
    al_sample_source_init(&src, &v);
    src.expect_generation = 1;
    src.generation = 1;
    al_sample_source_as_source(&src, &as);
    CHECK(al_source_read(&as, buf, &got) == AL_OK, "gen ok");
    al_sample_source_set_generation(&src, 2);
    got = 4;
    CHECK(al_source_read(&as, buf, &got) == AL_ERR_IO, "invalidated");
}

static void test_cancel(void)
{
    int16_t mono[8] = {0};
    al_sample_view v;
    al_sample_source src;
    al_source as;
    int16_t buf[8];
    uint32_t got = 4;
    memset(&v, 0, sizeof(v));
    v.ch[0] = mono;
    v.channels = 1;
    v.frames = 8;
    v.rate = 44100.0f;
    al_sample_source_init(&src, &v);
    al_sample_source_cancel(&src);
    al_sample_source_as_source(&src, &as);
    CHECK(al_source_read(&as, buf, &got) == AL_ERR_CANCELLED, "cancel");
}

static void test_pool_layout_parse(void)
{
    int16_t mono[16];
    al_pool_entry_image img;
    al_sample_view v;
    uint32_t i;
    for (i = 0; i < 16; i++)
        mono[i] = (int16_t)(1000 - (int)i);
    CHECK(al_pool_entry_build(&img, mono, NULL, 1, 16, 44100.0f, "impulse") == AL_OK, "build");
    CHECK(al_pool_entry_parse(&img, &v) == AL_OK, "parse");
    CHECK(v.frames == 16 && v.channels == 1 && v.ch[0] == mono, "fields");
    CHECK(v.rate == 44100.0f, "rate");
}

static void test_empty_reject(void)
{
    al_sample_view v;
    memset(&v, 0, sizeof(v));
    v.channels = 1;
    v.rate = 44100.0f;
    /* frames==0 or null ch[0] */
    CHECK(al_sample_view_validate(&v) == AL_ERR_EMPTY, "empty");
}

static void test_e2e_frozen_a1(void)
{
    /* Planar sine → sample source → frozen A1 analyze; compare midi to known A4. */
    enum { N = 22050 };
    static int16_t mono[N];
    al_sample_view v;
    al_sample_source src;
    al_source as;
    al_config cfg;
    al_scratch scratch;
    unsigned char mem[1 << 18];
    al_note notes[16];
    al_result res;
    uint32_t i;
    for (i = 0; i < N; i++)
        mono[i] = (int16_t)(0.5f * 32767.0f * sinf(2.0f * 3.14159265f * 440.0f * (float)i / 44100.0f));
    memset(&v, 0, sizeof(v));
    v.ch[0] = mono;
    v.channels = 1;
    v.frames = N;
    v.rate = 44100.0f;
    al_sample_source_init(&src, &v);
    al_sample_source_as_source(&src, &as);
    al_config_defaults(&cfg);
    CHECK(al_scratch_bind(&scratch, mem, sizeof(mem)) == AL_OK, "scratch");
    al_result_init(&res, notes, 16);
    CHECK(al_analyze(&as, &cfg, &scratch, &res) == AL_OK, "analyze");
    CHECK(res.count >= 1 && notes[0].midi == 69, "A4 via sample source");
}

static void test_wav_fwd_and_malformed(void)
{
    al_wav_fwd w;
    al_status st = al_wav_fwd_open(&w, "../audio_lab_a1/fixtures/dev/sine_m69_44100.wav");
    if (st != AL_OK) {
        fprintf(stderr, "SKIP wav_fwd (run make fixtures in audio_lab_a1)\n");
        return;
    }
    {
        al_source as;
        al_config cfg;
        al_scratch scratch;
        unsigned char mem[1 << 18];
        al_note notes[16];
        al_result res;
        al_wav_fwd_as_source(&w, &as);
        al_config_defaults(&cfg);
        al_scratch_bind(&scratch, mem, sizeof(mem));
        al_result_init(&res, notes, 16);
        CHECK(al_analyze(&as, &cfg, &scratch, &res) == AL_OK, "fwd analyze");
        CHECK(res.count >= 1 && notes[0].midi == 69, "fwd A4");
    }
    al_wav_fwd_close(&w);
    st = al_wav_fwd_open(&w, "../audio_lab_a1/fixtures/malformed/not_riff.bin");
    CHECK(st != AL_OK, "reject not_riff");
    if (st == AL_OK)
        al_wav_fwd_close(&w);
}

int main(void)
{
    test_planar_identity();
    test_start_end_window();
    test_invalidation();
    test_cancel();
    test_pool_layout_parse();
    test_empty_reject();
    test_e2e_frozen_a1();
    test_wav_fwd_and_malformed();
    if (g_fail) {
        fprintf(stderr, "%d failures\n", g_fail);
        return 1;
    }
    printf("test_a2a_acquisition: ok (mock/layout/host — not firmware-backed)\n");
    return 0;
}
