/* A2C experimental compact bassline pitch probe — separate from frozen A1 YIN.
 * Downsampled AMDF over a short ring; intended for MIDI 24–48 research. */
#ifndef AL_PITCH_MIN_H
#define AL_PITCH_MIN_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef enum alp_status {
    ALP_OK = 0,
    ALP_ERR_PARAM = -1,
    ALP_ERR_CANCELLED = -2,
    ALP_ERR_CAPACITY = -3
} alp_status;

#define ALP_RING_MAX 1024

typedef struct alp_config {
    uint32_t sample_rate;
    float min_hz; /* default ~32.7 (C1) for bass profile */
    float max_hz; /* default ~200 */
    float a4_hz;
    float conf_min;
    float silence_amp;
    uint16_t downsample; /* 1,2,4 — anti-alias is box-mean; document usable range */
    uint16_t hop;
} alp_config;

typedef struct alp_note {
    uint32_t onset_frame;
    uint32_t duration_frames;
    uint8_t midi;
    uint8_t velocity;
    float freq_hz;
    float conf;
} alp_note;

typedef struct alp_state {
    alp_config cfg;
    int16_t ring[ALP_RING_MAX];
    uint16_t ring_n;
    uint16_t ring_cap;
    uint32_t frame;
    uint32_t hop_left;
    float ds_acc;
    uint16_t ds_fill;
    int in_note;
    int voiced;
    uint32_t pending_onset;
    uint8_t cand_midi;
    uint8_t cand_count;
    alp_note cur;
    float smooth_hz;
    float amp_ema;
    volatile int cancel;
} alp_state;

void alp_config_bass_defaults(alp_config *c, uint32_t rate);
size_t alp_state_bytes(void);
alp_status alp_init(alp_state *s, const alp_config *c);
void alp_cancel(alp_state *s);
alp_status alp_process(alp_state *s, const int16_t *mono, uint32_t nframes, alp_note *out, uint32_t out_cap,
                       uint32_t *out_count);
alp_status alp_finish(alp_state *s, alp_note *out, uint32_t out_cap, uint32_t *out_count);

#ifdef __cplusplus
}
#endif
#endif
