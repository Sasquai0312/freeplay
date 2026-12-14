/* Research exporter. Writes one GAR1 record from the existing S1 rhythm engine. */
#include "al_rhythm_min.h"
#define A2JH1_HOST 1
#include "../src/snapshot_load.c"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int read_pcm16(const char *path, int16_t **out, uint32_t *frames, uint16_t *ch, uint32_t *rate)
{
    FILE *fp = fopen(path, "rb");
    unsigned char hdr[44];
    uint32_t data_bytes, i;
    uint16_t audio_format, bits, channels, block;
    int16_t *pcm;
    if (!fp)
        return 0;
    if (fread(hdr, 1, 44, fp) != 44) {
        fclose(fp);
        return 0;
    }
    audio_format = (uint16_t)(hdr[20] | (hdr[21] << 8));
    channels = (uint16_t)(hdr[22] | (hdr[23] << 8));
    bits = (uint16_t)(hdr[34] | (hdr[35] << 8));
    block = (uint16_t)(hdr[32] | (hdr[33] << 8));
    *rate = (uint32_t)hdr[24] | ((uint32_t)hdr[25] << 8) | ((uint32_t)hdr[26] << 16) | ((uint32_t)hdr[27] << 24);
    data_bytes = (uint32_t)hdr[40] | ((uint32_t)hdr[41] << 8) | ((uint32_t)hdr[42] << 16) | ((uint32_t)hdr[43] << 24);
    if (memcmp(hdr, "RIFF", 4) || memcmp(hdr + 8, "WAVE", 4) || audio_format != 1 || bits != 16 ||
        (channels != 1 && channels != 2) || block != channels * 2 || !data_bytes || (data_bytes % block)) {
        fclose(fp);
        return 0;
    }
    pcm = malloc(data_bytes);
    if (!pcm || fread(pcm, 1, data_bytes, fp) != data_bytes) {
        free(pcm);
        fclose(fp);
        return 0;
    }
    fclose(fp);
    for (i = 0; i < data_bytes / 2; i++) {
        unsigned char *b = (unsigned char *)pcm + i * 2;
        pcm[i] = (int16_t)(b[0] | (b[1] << 8));
    }
    *out = pcm;
    *frames = data_bytes / block;
    *ch = channels;
    return 1;
}

static int analyze(const int16_t *pcm, uint32_t frames, uint16_t ch, uint32_t rate, float bpm,
                   float sens, uint8_t steps, uint8_t vel[64])
{
    alr_state st;
    alr_config cfg;
    alr_event ev[8];
    float step_frames = (float)rate * 15.0f / bpm;
    uint32_t pos = 0;
    memset(vel, 0, 64);
    alr_config_defaults(&cfg, rate, ch);
    cfg.sensitivity = sens;
    if (alr_init(&st, &cfg) != ALR_OK)
        return 0;
    while (pos < frames && (float)pos < step_frames * (float)steps) {
        uint32_t n = frames - pos, got = 0, i;
        if (n > 256)
            n = 256;
        if (alr_process(&st, pcm + pos * ch, n, ev, 8, &got) != ALR_OK)
            return 0;
        for (i = 0; i < got; i++) {
            uint32_t k = (uint32_t)((float)ev[i].onset_frame / step_frames + 0.5f);
            if (k < steps && !vel[k]) {
                uint8_t v = ev[i].velocity ? ev[i].velocity : 1;
                if (v > 127)
                    return 0;
                vel[k] = v;
            }
        }
        pos += n;
    }
    return 1;
}

static void wr16(uint8_t *p, uint16_t v)
{
    p[0] = (uint8_t)v;
    p[1] = (uint8_t)(v >> 8);
}

static void wr32(uint8_t *p, uint32_t v)
{
    p[0] = (uint8_t)v;
    p[1] = (uint8_t)(v >> 8);
    p[2] = (uint8_t)(v >> 16);
    p[3] = (uint8_t)(v >> 24);
}

static uint32_t fnv(const uint8_t *p, uint32_t n)
{
    uint32_t h = 2166136261u, i;
    for (i = 0; i < n; i++) {
        h ^= p[i];
        h *= 16777619u;
    }
    return h;
}

int main(int argc, char **argv)
{
    const char *wav, *dest;
    unsigned steps, sens, bpm_x10;
    int16_t *pcm = NULL;
    uint32_t frames = 0, rate = 0;
    uint16_t ch = 0;
    uint8_t vel[64], rec[80], got[64], gsteps = 0, gsens = 0;
    uint16_t gbpm = 0;
    FILE *fp;
    unsigned i, occupied = 0;
    if (argc == 2 && strcmp(argv[1], "--self-test") == 0) {
        memset(rec, 0, 80);
        wr32(rec, 0x31524147u);
        wr16(rec + 4, 1);
        wr16(rec + 6, 0);
        rec[8] = 55;
        wr16(rec + 10, 1200);
        wr32(rec + 76, fnv(rec, 76));
        if (a2jh1_check_rhythm(rec, 80, got, &gbpm, &gsteps, &gsens))
            return 2;
        wr16(rec + 6, 16);
        rec[12 + 20] = 10;
        wr32(rec + 76, fnv(rec, 76));
        if (a2jh1_check_rhythm(rec, 80, got, &gbpm, &gsteps, &gsens))
            return 3;
        rec[12 + 20] = 0;
        rec[12] = 200;
        wr32(rec + 76, fnv(rec, 76));
        if (a2jh1_check_rhythm(rec, 80, got, &gbpm, &gsteps, &gsens))
            return 4;
        printf("self_test PASS\n");
        return 0;
    }
    if (argc != 6) {
        fprintf(stderr, "usage: gar_export WAV DEST STEPS SENS_PCT BPM_X10\n");
        return 2;
    }
    wav = argv[1];
    dest = argv[2];
    steps = (unsigned)strtoul(argv[3], NULL, 10);
    sens = (unsigned)strtoul(argv[4], NULL, 10);
    bpm_x10 = (unsigned)strtoul(argv[5], NULL, 10);
    if (steps < 1 || steps > 64 || sens > 100 || bpm_x10 < 200 || bpm_x10 > 4000) {
        fprintf(stderr, "rejected configuration\n");
        return 2;
    }
    if (!read_pcm16(wav, &pcm, &frames, &ch, &rate)) {
        fprintf(stderr, "rejected wav\n");
        return 2;
    }
    if (!analyze(pcm, frames, ch, rate, (float)bpm_x10 / 10.0f, (float)sens / 100.0f, (uint8_t)steps, vel)) {
        fprintf(stderr, "analysis failed\n");
        free(pcm);
        return 2;
    }
    free(pcm);
    memset(rec, 0, 80);
    wr32(rec, 0x31524147u);
    wr16(rec + 4, 1);
    wr16(rec + 6, (uint16_t)steps);
    rec[8] = (uint8_t)sens;
    wr16(rec + 10, (uint16_t)bpm_x10);
    memcpy(rec + 12, vel, 64);
    wr32(rec + 76, fnv(rec, 76));
    if (!a2jh1_check_rhythm(rec, 80, got, &gbpm, &gsteps, &gsens)) {
        fprintf(stderr, "exporter produced a record the checker rejected\n");
        return 2;
    }
    fp = fopen(dest, "wb");
    if (!fp || fwrite(rec, 1, 80, fp) != 80) {
        fprintf(stderr, "write failed\n");
        if (fp)
            fclose(fp);
        return 2;
    }
    fclose(fp);
    for (i = 0; i < steps; i++)
        if (vel[i])
            occupied++;
    printf("steps %u sens %u bpm_x10 %u occupied %u\n", steps, sens, bpm_x10, occupied);
    printf("vel");
    for (i = 0; i < steps; i++)
        if (vel[i])
            printf(" %u:%u", i, vel[i]);
    printf("\n");
    return 0;
}
