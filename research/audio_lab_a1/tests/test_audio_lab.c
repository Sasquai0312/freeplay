/* Audio Lab A1 unit + fixture tests (host). */
#define _POSIX_C_SOURCE 200809L
#include "al_wav.h"
#include "audio_lab.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int g_fail;

#define CHECK(cond, msg)                                                                           \
    do {                                                                                           \
        if (!(cond)) {                                                                             \
            fprintf(stderr, "FAIL %s:%d: %s\n", __FILE__, __LINE__, msg);                         \
            g_fail++;                                                                              \
        }                                                                                          \
    } while (0)

static void gen_sine(int16_t *dst, uint32_t n, float rate, float hz, float amp)
{
    uint32_t i;
    for (i = 0; i < n; i++) {
        float s = amp * sinf(2.0f * 3.14159265f * hz * (float)i / rate);
        dst[i] = (int16_t)(s * 32767.0f);
    }
}

static void test_pitch_algos(void)
{
    enum { N = 2048 };
    float x[N];
    float work[N];
    float rate = 44100.0f;
    float hz = 440.0f;
    float fy = 0, cy = 0, fn = 0, cn = 0;
    uint32_t i;
    for (i = 0; i < N; i++)
        x[i] = 0.5f * sinf(2.0f * 3.14159265f * hz * (float)i / rate);
    CHECK(al_pitch_yin(x, N, rate, 80.0f, 1000.0f, &fy, &cy, work) == AL_OK, "yin ok");
    CHECK(al_pitch_nacf(x, N, rate, 80.0f, 1000.0f, &fn, &cn, work) == AL_OK, "nacf ok");
    CHECK(fabsf(fy - hz) / hz < 0.01f, "yin freq");
    CHECK(fabsf(fn - hz) / hz < 0.02f, "nacf freq");
    CHECK(cy > 0.7f, "yin conf");
    CHECK(cn > 0.5f, "nacf conf");
}

static void test_analyze_sine(void)
{
    enum { N = 44100 / 2 };
    int16_t pcm[N];
    al_mem_source mem;
    al_source src;
    al_config cfg;
    al_scratch scratch;
    unsigned char scratch_mem[1 << 18];
    al_note notes[32];
    al_result res;

    gen_sine(pcm, N, 44100.0f, 440.0f, 0.5f);
    al_mem_source_init(&mem, pcm, N, 44100, 1);
    al_mem_source_as_source(&mem, &src);
    al_config_defaults(&cfg);
    cfg.pitch_conf_min = 0.7f;
    CHECK(al_scratch_bind(&scratch, scratch_mem, sizeof(scratch_mem)) == AL_OK, "scratch");
    al_result_init(&res, notes, 32);
    CHECK(al_analyze(&src, &cfg, &scratch, &res) == AL_OK, "analyze");
    CHECK(res.count >= 1, "got note");
    if (res.count >= 1)
        CHECK(notes[0].midi == 69, "A4 midi");
}

static void test_silence(void)
{
    enum { N = 8000 };
    int16_t pcm[N];
    al_mem_source mem;
    al_source src;
    al_config cfg;
    al_scratch scratch;
    unsigned char scratch_mem[1 << 18];
    al_note notes[16];
    al_result res;
    memset(pcm, 0, sizeof(pcm));
    al_mem_source_init(&mem, pcm, N, 16000, 1);
    al_mem_source_as_source(&mem, &src);
    al_config_defaults(&cfg);
    CHECK(al_scratch_bind(&scratch, scratch_mem, sizeof(scratch_mem)) == AL_OK, "scratch");
    al_result_init(&res, notes, 16);
    CHECK(al_analyze(&src, &cfg, &scratch, &res) == AL_OK, "analyze silence");
    CHECK(res.count == 0, "no notes on silence");
}

static void test_cancel(void)
{
    enum { N = 44100 };
    int16_t pcm[N];
    al_mem_source mem;
    al_source src;
    al_config cfg;
    al_scratch scratch;
    unsigned char scratch_mem[1 << 18];
    al_note notes[16];
    al_result res;
    gen_sine(pcm, N, 44100.0f, 220.0f, 0.4f);
    al_mem_source_init(&mem, pcm, N, 44100, 1);
    al_mem_source_cancel(&mem);
    al_mem_source_as_source(&mem, &src);
    al_config_defaults(&cfg);
    CHECK(al_scratch_bind(&scratch, scratch_mem, sizeof(scratch_mem)) == AL_OK, "scratch");
    al_result_init(&res, notes, 16);
    CHECK(al_analyze(&src, &cfg, &scratch, &res) == AL_ERR_CANCELLED, "cancelled");
}

static void test_map_steps(void)
{
    al_note notes[4];
    al_result res;
    al_map_config mcfg;
    al_gen_event ev[16];
    al_map_result map;
    uint32_t steps_list[3] = {16, 32, 64};
    uint32_t si;

    memset(notes, 0, sizeof(notes));
    notes[0].onset_frame = 0;
    notes[0].duration_frames = 22050;
    notes[0].midi = 60;
    notes[0].velocity = 100;
    notes[1].onset_frame = 22050;
    notes[1].duration_frames = 22050;
    notes[1].midi = 62;
    notes[1].velocity = 90;
    al_result_init(&res, notes, 4);
    res.count = 2;
    res.sample_rate = 44100;

    for (si = 0; si < 3; si++) {
        al_map_config_defaults(&mcfg);
        mcfg.steps = steps_list[si];
        mcfg.dest_bpm = 120.0f;
        mcfg.quantize = 1;
        mcfg.time_mode = AL_TIME_FIT;
        al_map_result_init(&map, ev, 16);
        CHECK(al_map_to_genesis(&res, 44100, &mcfg, &map) == AL_OK, "map");
        CHECK(map.count >= 1, "mapped events");
        CHECK(map.events[0].tick % mcfg.ticks_per_step == 0, "quantized");
        CHECK(map.events[0].channel == 0, "channel host field present");
    }
}

static void test_wav_and_malformed(void)
{
    al_wav_source w;
    al_status st;
    st = al_wav_open(&w, "fixtures/dev/sine_m69_44100.wav");
    if (st == AL_OK) {
        al_source src;
        al_config cfg;
        al_scratch scratch;
        unsigned char scratch_mem[1 << 18];
        al_note notes[16];
        al_result res;
        al_wav_as_source(&w, &src);
        al_config_defaults(&cfg);
        al_scratch_bind(&scratch, scratch_mem, sizeof(scratch_mem));
        al_result_init(&res, notes, 16);
        CHECK(al_analyze(&src, &cfg, &scratch, &res) == AL_OK, "wav analyze");
        CHECK(res.count >= 1 && notes[0].midi == 69, "wav A4");
        al_wav_close(&w);
    } else {
        fprintf(stderr, "SKIP wav fixture (run make fixtures)\n");
    }

    st = al_wav_open(&w, "fixtures/malformed/not_riff.bin");
    CHECK(st != AL_OK, "reject not_riff");
    if (st == AL_OK)
        al_wav_close(&w);
    st = al_wav_open(&w, "fixtures/malformed/trunc.wav");
    CHECK(st != AL_OK, "reject trunc");
    if (st == AL_OK)
        al_wav_close(&w);
    st = al_wav_open(&w, "fixtures/malformed/empty.wav");
    CHECK(st != AL_OK, "reject empty");
    if (st == AL_OK)
        al_wav_close(&w);
}

static void test_rhythm(void)
{
    al_wav_source w;
    al_status st = al_wav_open(&w, "fixtures/dev/rhythm_4_120.wav");
    if (st != AL_OK) {
        fprintf(stderr, "SKIP rhythm fixture\n");
        return;
    }
    {
        al_source src;
        al_config cfg;
        al_scratch scratch;
        unsigned char scratch_mem[1 << 18];
        al_note notes[32];
        al_result res;
        al_wav_as_source(&w, &src);
        al_config_defaults(&cfg);
        cfg.mode = AL_MODE_RHYTHM;
        cfg.onset_sensitivity = 0.6f;
        al_scratch_bind(&scratch, scratch_mem, sizeof(scratch_mem));
        al_result_init(&res, notes, 32);
        CHECK(al_analyze(&src, &cfg, &scratch, &res) == AL_OK, "rhythm analyze");
        CHECK(res.count >= 3 && res.count <= 6, "about 4 onsets");
    }
    al_wav_close(&w);
}

static void test_determinism(void)
{
    enum { N = 22050 };
    int16_t pcm[N];
    al_mem_source mem;
    al_source src;
    al_config cfg;
    al_scratch scratch;
    unsigned char scratch_mem[1 << 18];
    al_note a[32], b[32];
    al_result ra, rb;
    gen_sine(pcm, N, 44100.0f, 220.0f, 0.5f);
    al_config_defaults(&cfg);
    al_scratch_bind(&scratch, scratch_mem, sizeof(scratch_mem));

    al_mem_source_init(&mem, pcm, N, 44100, 1);
    al_mem_source_as_source(&mem, &src);
    al_result_init(&ra, a, 32);
    CHECK(al_analyze(&src, &cfg, &scratch, &ra) == AL_OK, "det1");

    al_mem_source_init(&mem, pcm, N, 44100, 1);
    al_mem_source_as_source(&mem, &src);
    al_result_init(&rb, b, 32);
    CHECK(al_analyze(&src, &cfg, &scratch, &rb) == AL_OK, "det2");
    CHECK(ra.count == rb.count, "det count");
    if (ra.count == rb.count && ra.count > 0) {
        CHECK(a[0].midi == b[0].midi, "det midi");
        CHECK(a[0].onset_frame == b[0].onset_frame, "det onset");
    }
}

int main(void)
{
    test_pitch_algos();
    test_analyze_sine();
    test_silence();
    test_cancel();
    test_map_steps();
    test_wav_and_malformed();
    test_rhythm();
    test_determinism();
    if (g_fail) {
        fprintf(stderr, "%d failures\n", g_fail);
        return 1;
    }
    printf("test_audio_lab: ok\n");
    return 0;
}
