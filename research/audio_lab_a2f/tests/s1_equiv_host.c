/* S1 arithmetic equivalence, host side. Built twice from the same source:
 *   -DENGINE_FROZEN  -> links research/audio_lab_a2c/src/al_rhythm_min.c (oracle)
 *   -DENGINE_S1      -> links research/audio_lab_a2f/src/al_rhythm_s1.c
 * Both binaries print one canonical line per case (status codes, event fields with the confidence
 * bits); tools/s1_equiv.sh compares the two outputs byte for byte.
 * Part A (built into both binaries, engine-independent) checks the arithmetic identities themselves. */
#include "al_rhythm_min.h"
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static uint64_t rng = 0x9E3779B97F4A7C15ull;
static uint32_t rnd(void)
{
    rng ^= rng << 13;
    rng ^= rng >> 7;
    rng ^= rng << 17;
    return (uint32_t)(rng >> 16);
}

static uint32_t fnv(uint32_t h, const void *p, size_t n)
{
    const unsigned char *b = p;
    while (n--) {
        h ^= *b++;
        h *= 16777619u;
    }
    return h;
}

/* Part A: identities over the proven domain. */
static int part_a(void)
{
    uint32_t d, q, bad = 0;
    uint64_t checks = 0;
    /* (1) quotient conversion: every reachable quotient 0..32768, float of u32 == float of u64 */
    for (q = 0; q <= 32768; q++) {
        float a = (float)(uint64_t)q / 32768.0f, b = (float)(uint32_t)q / 32768.0f;
        if (memcmp(&a, &b, 4))
            bad++;
        checks++;
    }
    /* (2) every divisor 1..65535 at the domain edges and on a dense sweep of dividends */
    for (d = 1; d <= 65535; d++) {
        uint64_t top = (uint64_t)d * 32768u, n;
        uint64_t edge[] = {0, 1, d - 1, d, d + 1, top / 2, top - d, top - 1, top};
        for (unsigned k = 0; k < sizeof edge / sizeof edge[0]; k++) {
            n = edge[k];
            if (n > top)
                continue;
            if ((uint64_t)((uint32_t)n / d) != n / d)
                bad++;
            checks++;
        }
        for (n = d % 977; n <= top; n += 4093u * d + 1) {
            if ((uint64_t)((uint32_t)n / d) != n / d)
                bad++;
            checks++;
        }
    }
    /* (3) accumulation never leaves 31 bits: worst case is every frame = 32768 for a full max hop */
    {
        uint64_t s64 = 0;
        uint32_t s32 = 0, f;
        for (f = 0; f < 65535; f++) {
            s64 += 32768u;
            s32 = s32 + 32768u;
            if (s64 != s32 || s32 >= 0x80000000u)
                bad++;
            checks++;
        }
        printf("A worst_case_hop_sum=%" PRIu64 " (limit 2^31=%u)\n", s64, 0x80000000u);
    }
    printf("A identity_checks=%" PRIu64 " mismatches=%u\n", checks, bad);
    return bad != 0;
}

/* Part B: engine differential cases. */
static void signal(int16_t *x, uint32_t frames, uint32_t ch, int kind, uint32_t rate)
{
    uint32_t i, c;
    uint32_t bpm = 40 + rnd() % 260, period = (uint32_t)((uint64_t)rate * 60 / bpm / (1 + rnd() % 4));
    uint32_t phase = rnd() % (period ? period : 1), decay = 50 + rnd() % 3000;
    int amp = 500 + (int)(rnd() % 32268);
    for (i = 0; i < frames; i++) {
        for (c = 0; c < ch; c++) {
            int v = 0;
            switch (kind) {
            case 0: /* click train at a random tempo with decay */ {
                uint32_t t = (i + phase + c * 37) % (period ? period : 1);
                v = t < decay ? (int)((int64_t)amp * (int)(decay - t) / (int)decay) * ((i & 1) ? 1 : -1) : 0;
                v += (int)(rnd() % 61) - 30;
                break;
            }
            case 1: /* white noise bursts */
                v = ((i / (1 + period / 3)) & 1) ? (int)(rnd() % 65536) - 32768 : (int)(rnd() % 201) - 100;
                break;
            case 2: /* full-scale extremes (overflow boundary) */
                v = (rnd() & 1) ? -32768 : 32767;
                if (((i / 4410) & 3) == 3)
                    v = 0;
                break;
            case 3: /* silence with sparse impulses */
                v = (rnd() % 2000 == 0) ? -32768 : 0;
                break;
            default: /* slow ramp */
                v = (int)((i * 7u + c * 999u) % 65536u) - 32768;
            }
            if (v > 32767)
                v = 32767;
            if (v < -32768)
                v = -32768;
            x[i * ch + c] = (int16_t)v;
        }
    }
}

static void run_case(int id, uint32_t rate, uint16_t ch, uint16_t hop, uint32_t frames, uint32_t chunk, int kind,
                     uint32_t out_cap, int cancel_at, float sens)
{
    int16_t *x;
    alr_config c;
    alr_state s;
    alr_event ev[512];
    uint32_t pos = 0, total = 0, h = 2166136261u, calls = 0, ech;
    int st_init, st = 0;
    alr_config_defaults(&c, rate, ch);
    ech = c.channels; /* 0 -> 1 by the defaults; 3 is rejected by alr_init but still sized safely */
    x = malloc((size_t)frames * ech * 2);
    signal(x, frames, ech, kind, rate ? rate : 44100);
    memset(&s, 0, sizeof s);
    c.hop = hop;
    c.sensitivity = sens;
    st_init = alr_init(&s, &c);
    while (st_init == ALR_OK && pos < frames) {
        uint32_t take = frames - pos < chunk ? frames - pos : chunk, got = 0, cap;
        if (cancel_at >= 0 && calls == (uint32_t)cancel_at)
            alr_cancel(&s);
        cap = out_cap - total < 512 ? out_cap - total : 512;
        st = alr_process(&s, x + (size_t)pos * ech, take, ev, cap, &got);
        calls++;
        if (st != ALR_OK)
            break;
        h = fnv(h, ev, (size_t)got * sizeof(alr_event));
        total += got;
        pos += take;
    }
    printf("B %d rate=%u ch=%u hop=%u frames=%u chunk=%u kind=%d cap=%u cancel=%d init=%d st=%d events=%u "
           "hash=%08x frame=%u emitted=%u hopq=%" PRIu64 " fill=%u\n",
           id, rate, ch, hop, frames, chunk, kind, out_cap, cancel_at, st_init, st, total, h, s.frame,
           s.events_emitted, s.hop_energy_q, s.hop_fill);
    free(x);
}

int main(int argc, char **argv)
{
    static const uint32_t rates[] = {0, 7999, 8000, 11025, 16000, 22050, 32000, 44100, 48000, 88200, 96000, 176400, 192000};
    static const uint32_t chunks[] = {1, 7, 64, 255, 256, 257, 1024, 4096, 100000};
    static const uint16_t hops[] = {0, 1, 31, 32, 33, 441, 1000, 4096, 32768, 65535};
    int id = 0, n_random = argc > 1 ? atoi(argv[1]) : 3000;
    int fail = part_a();
    /* deterministic grid */
    for (unsigned r = 0; r < sizeof rates / sizeof *rates; r++)
        for (uint16_t ch = 0; ch <= 3; ch++)
            run_case(id++, rates[r], ch, 0, 12000, 256, 0, 512, -1, 0.55f);
    for (unsigned k = 0; k < sizeof chunks / sizeof *chunks; k++)
        for (int kind = 0; kind < 5; kind++)
            run_case(id++, 44100, 1 + (kind & 1), 0, 44100, chunks[k], kind, 512, -1, 0.55f);
    for (unsigned k = 0; k < sizeof hops / sizeof *hops; k++)
        for (uint16_t ch = 1; ch <= 2; ch++)
            run_case(id++, 44100, ch, hops[k], 200000, 256, 2, 512, -1, 0.55f);
    for (int cap = 0; cap <= 3; cap++)
        run_case(id++, 44100, 1, 0, 88200, 256, 0, (uint32_t)cap, -1, 0.9f);
    for (int ca = 0; ca <= 3; ca++)
        run_case(id++, 44100, 2, 0, 44100, 512, 0, 512, ca, 0.55f);
    /* randomized */
    for (int i = 0; i < n_random; i++) {
        uint32_t rate = rates[2 + rnd() % (sizeof rates / sizeof *rates - 2)];
        uint16_t ch = 1 + rnd() % 2, hop = (rnd() % 4 == 0) ? (uint16_t)(rnd() % 65536) : 0;
        uint32_t frames = 1 + rnd() % (rnd() % 8 == 0 ? 400000 : 60000);
        uint32_t chunk = 1 + rnd() % (rnd() % 2 ? 300 : 5000);
        float sens = (float)(rnd() % 101) / 100.0f;
        run_case(id++, rate, ch, hop, frames, chunk, rnd() % 5, rnd() % 10 == 0 ? rnd() % 8 : 512,
                 rnd() % 20 == 0 ? (int)(rnd() % 6) : -1, sens);
    }
    printf("cases=%d part_a=%s\n", id, fail ? "FAIL" : "PASS");
    return fail;
}
