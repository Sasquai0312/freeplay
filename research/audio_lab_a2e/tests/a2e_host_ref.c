/* Host reference for the A2E firmware-backed run: same frozen engine, same A2D reader/session,
 * same 256-frame chunking and FNV-1a checksum as src/a2e_harness.c, over a raw interleaved file.
 * usage: a2e_host_ref RAW CHANNELS START_Q15 END_Q15
 * prints: frames start end checksum nevents, then "ev onset midi velocity conf_bits" lines. */
#include "al_rhythm_min.h"
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct a2d_sample_view {
    const int16_t *ch0;
    const int16_t *ch1;
    uint32_t channels, frames, rate, start, end;
} a2d_sample_view;
typedef struct a2d_reader {
    a2d_sample_view view;
    uint32_t pos, generation, expect_generation;
    volatile int cancel;
} a2d_reader;
int a2d_reader_init(a2d_reader *r, const a2d_sample_view *v);
int a2d_reader_read(a2d_reader *r, int16_t *interleaved, uint32_t *nframes);
int a2d_session_init(void *s, const alr_config *cfg);
int a2d_session_begin(void *s);
int a2d_session_step(void *s, const int16_t *pcm, uint32_t nframes, alr_event *out, uint32_t out_cap,
                     uint32_t *out_count);
int a2d_session_finish(void *s);

#define CHUNK 256
#define EV_CAP 64

int main(int argc, char **argv)
{
    FILE *f;
    long sz;
    int16_t *x, *ch0, *ch1 = NULL, buf[CHUNK * 2];
    uint32_t nch, frames, sq, eq, i, nev = 0, sum = 2166136261u;
    uint64_t sess[16];
    a2d_sample_view v;
    a2d_reader r;
    alr_config cfg;
    alr_event ev[EV_CAP];
    if (argc != 5)
        return 2;
    nch = (uint32_t)atoi(argv[2]);
    sq = (uint32_t)atoi(argv[3]);
    eq = (uint32_t)atoi(argv[4]);
    f = fopen(argv[1], "rb");
    if (!f)
        return 2;
    fseek(f, 0, SEEK_END);
    sz = ftell(f);
    fseek(f, 0, SEEK_SET);
    x = malloc((size_t)sz);
    if (fread(x, 1, (size_t)sz, f) != (size_t)sz)
        return 2;
    fclose(f);
    frames = (uint32_t)(sz / 2 / nch);
    ch0 = malloc(frames * 2);
    for (i = 0; i < frames; i++)
        ch0[i] = x[i * nch];
    if (nch == 2) {
        ch1 = malloc(frames * 2);
        for (i = 0; i < frames; i++)
            ch1[i] = x[i * 2 + 1];
    }
    memset(&v, 0, sizeof v);
    v.ch0 = ch0;
    v.ch1 = ch1;
    v.channels = nch;
    v.frames = frames;
    v.rate = 44100;
    v.start = (uint32_t)(((uint64_t)sq * frames) >> 15);
    v.end = eq >= 32768 ? frames : (uint32_t)(((uint64_t)eq * frames) >> 15);
    if (a2d_reader_init(&r, &v) != 0)
        return 3;
    alr_config_defaults(&cfg, 44100, (uint16_t)nch);
    if (a2d_session_init(sess, &cfg) != 0 || a2d_session_begin(sess) != 0)
        return 3;
    for (;;) {
        uint32_t nf = CHUNK, g = 0;
        if (a2d_reader_read(&r, buf, &nf) != 0)
            return 4;
        if (!nf)
            break;
        for (i = 0; i < nf * nch; i++) {
            sum ^= (uint16_t)buf[i];
            sum *= 16777619u;
        }
        if (a2d_session_step(sess, buf, nf, ev + nev, EV_CAP - nev, &g) != 0)
            return 5;
        nev += g;
    }
    a2d_session_finish(sess);
    printf("%u %u %u %u %u\n", frames, v.start, v.end, sum, nev);
    for (i = 0; i < nev; i++) {
        uint32_t cb;
        memcpy(&cb, &ev[i].onset_conf, 4);
        printf("ev %u %u %u %08x\n", ev[i].onset_frame, ev[i].midi, ev[i].velocity, cb);
    }
    return 0;
}
