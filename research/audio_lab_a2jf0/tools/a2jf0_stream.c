/* Host-only streaming check for the existing rhythm engine.
 * Does not modify production sources. Compiles al_rhythm_min.c beside this file. */
#include "al_rhythm_min.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define CAP 256
#define RATE 44100u

static int g_fail;

static void expect(int cond, const char *msg)
{
    if (!cond) {
        printf("FAIL %s\n", msg);
        g_fail++;
    } else {
        printf("PASS %s\n", msg);
    }
}

static void fill_clicks(int16_t *pcm, uint32_t frames, uint16_t ch, const uint32_t *at, uint32_t n)
{
    uint32_t i, k;
    memset(pcm, 0, frames * ch * sizeof(int16_t));
    for (k = 0; k < n; k++) {
        if (at[k] >= frames)
            continue;
        for (i = 0; i < 64 && at[k] + i < frames; i++) {
            int16_t v = (int16_t)(20000 - (int)i * 200);
            uint32_t c;
            for (c = 0; c < ch; c++)
                pcm[(at[k] + i) * ch + c] = v;
        }
    }
}

static uint32_t run_chunks(const int16_t *pcm, uint32_t frames, uint16_t ch, uint32_t chunk,
                           alr_event *out, uint32_t cap, int *status)
{
    alr_state st;
    alr_config cfg;
    uint32_t pos = 0, n = 0;
    alr_config_defaults(&cfg, RATE, ch);
    *status = alr_init(&st, &cfg);
    if (*status != ALR_OK)
        return 0;
    while (pos < frames) {
        uint32_t nfr = frames - pos, got = 0;
        alr_status r;
        if (nfr > chunk)
            nfr = chunk;
        r = alr_process(&st, pcm + pos * ch, nfr, out + n, cap - n, &got);
        if (r != ALR_OK) {
            *status = r;
            return n;
        }
        n += got;
        pos += nfr;
        if (n > cap) {
            *status = ALR_ERR_CAPACITY;
            return n;
        }
    }
    *status = ALR_OK;
    return n;
}

static int same_events(const alr_event *a, uint32_t na, const alr_event *b, uint32_t nb)
{
    uint32_t i;
    if (na != nb)
        return 0;
    for (i = 0; i < na; i++) {
        if (a[i].onset_frame != b[i].onset_frame || a[i].velocity != b[i].velocity ||
            a[i].midi != b[i].midi)
            return 0;
    }
    return 1;
}

static void steps_of(const alr_event *ev, uint32_t n, uint8_t *vel, uint32_t steps, float step_frames)
{
    uint32_t i;
    memset(vel, 0, steps);
    for (i = 0; i < n; i++) {
        uint32_t k = (uint32_t)((float)ev[i].onset_frame / step_frames + 0.5f);
        if (k < steps && !vel[k])
            vel[k] = ev[i].velocity ? ev[i].velocity : 1;
    }
}

/* Restricted envelope used only by this harness. Not the native parser. */
static int envelope_pcm16(uint16_t format, uint16_t channels, uint16_t bits, uint32_t rate,
                          uint32_t data_bytes, uint32_t file_bytes, uint32_t data_off)
{
    uint32_t block;
    if (format != 1 || (channels != 1 && channels != 2) || bits != 16)
        return 0;
    if (rate < 8000 || rate > 96000)
        return 0;
    block = (uint32_t)channels * 2u;
    if (!block || data_bytes % block)
        return 0;
    if (data_off > file_bytes || data_bytes > file_bytes - data_off)
        return 0;
    if (data_bytes / block > 10000000u)
        return 0;
    return 1;
}

int main(void)
{
    enum { FR = 44100 };
    int16_t *pcm = calloc(FR * 2, sizeof(int16_t));
    alr_event full[CAP], part[CAP];
    uint32_t clicks[] = {4000, 12000, 20000, 30000};
    uint32_t chunks[] = {1, 32, 255, 256, 257, 441, 1024, 4096, FR};
    uint32_t i, nfull;
    int st = 0;
    uint8_t vel_a[64], vel_b[64];
    float step = (float)RATE * 15.0f / 120.0f;
    printf("alr_state_bytes %zu\n", alr_state_bytes());
    printf("alr_event_bytes %zu\n", sizeof(alr_event));
    expect(pcm != NULL, "buffer");
    fill_clicks(pcm, FR, 1, clicks, 4);
    nfull = run_chunks(pcm, FR, 1, FR, full, CAP, &st);
    expect(st == ALR_OK && nfull >= 4, "full pass emits the clicks");
    printf("full_events %u first_onset %u vel %u\n", nfull, nfull ? full[0].onset_frame : 0,
           nfull ? full[0].velocity : 0);
    for (i = 0; i < sizeof chunks / sizeof chunks[0]; i++) {
        uint32_t n;
        char msg[64];
        n = run_chunks(pcm, FR, 1, chunks[i], part, CAP, &st);
        snprintf(msg, sizeof msg, "mono chunk %u matches full", chunks[i]);
        expect(st == ALR_OK && same_events(full, nfull, part, n), msg);
    }
    fill_clicks(pcm, FR, 2, clicks, 4);
    nfull = run_chunks(pcm, FR, 2, FR, full, CAP, &st);
    expect(st == ALR_OK && nfull >= 4, "stereo full pass");
    for (i = 0; i < 4; i++) {
        uint32_t n = run_chunks(pcm, FR, 2, chunks[i], part, CAP, &st);
        char msg[64];
        snprintf(msg, sizeof msg, "stereo chunk %u matches full", chunks[i]);
        expect(st == ALR_OK && same_events(full, nfull, part, n), msg);
    }
    steps_of(full, nfull, vel_a, 64, step);
    {
        uint32_t n = run_chunks(pcm, FR, 2, 256, part, CAP, &st);
        steps_of(part, n, vel_b, 64, step);
        expect(st == ALR_OK && memcmp(vel_a, vel_b, 64) == 0, "step velocities match at 256-frame chunks");
    }
    /* A second pass of the same buffer is deterministic. */
    {
        uint32_t n = run_chunks(pcm, FR, 2, 256, part, CAP, &st);
        expect(st == ALR_OK && same_events(full, nfull, part, n), "repeat is deterministic");
    }
    /* out_cap 0 must fail rather than publish. */
    {
        alr_state s;
        alr_config c;
        uint32_t got = 99;
        alr_config_defaults(&c, RATE, 1);
        alr_init(&s, &c);
        fill_clicks(pcm, 8000, 1, clicks, 1);
        st = alr_process(&s, pcm, 8000, NULL, 0, &got);
        expect(st == ALR_ERR_CAPACITY && got == 0, "zero event capacity does not publish");
    }
    /* Cancel before the feed returns the cancel status. */
    {
        alr_state s;
        alr_config c;
        uint32_t got = 7;
        alr_event ev;
        alr_config_defaults(&c, RATE, 1);
        alr_init(&s, &c);
        alr_cancel(&s);
        st = alr_process(&s, pcm, 100, &ev, 1, &got);
        expect(st == ALR_ERR_CANCELLED && got == 0, "cancel publishes nothing");
    }
    expect(envelope_pcm16(1, 1, 16, 44100, 2000, 2044, 44), "plain pcm16 accepted");
    expect(envelope_pcm16(1, 2, 16, 44100, 4000, 4100, 78), "stereo with a leading chunk accepted");
    expect(!envelope_pcm16(3, 1, 32, 44100, 4000, 4044, 44), "float rejected");
    expect(!envelope_pcm16(1, 1, 24, 48000, 3000, 3044, 44), "24-bit rejected");
    expect(!envelope_pcm16(1, 1, 8, 44100, 1000, 1044, 44), "8-bit rejected");
    expect(!envelope_pcm16(1, 1, 16, 44100, 2000, 1000, 44), "truncated data rejected");
    expect(!envelope_pcm16(1, 1, 16, 44100, 1001, 1100, 44), "odd data length rejected");
    expect(!envelope_pcm16(1, 6, 16, 44100, 1200, 1300, 44), "six channels rejected");
    printf("failures %d\n", g_fail);
    free(pcm);
    return g_fail ? 1 : 0;
}
