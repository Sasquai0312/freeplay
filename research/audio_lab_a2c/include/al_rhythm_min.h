/* A2C experimental minimal rhythm engine — separate from frozen A1.
 * Streaming onset detection with tiny fixed state. Host research only. */
#ifndef AL_RHYTHM_MIN_H
#define AL_RHYTHM_MIN_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef enum alr_status {
    ALR_OK = 0,
    ALR_ERR_PARAM = -1,
    ALR_ERR_CANCELLED = -2,
    ALR_ERR_CAPACITY = -3
} alr_status;

typedef struct alr_config {
    uint32_t sample_rate;
    uint16_t channels;       /* 1 or 2; stereo averaged */
    uint16_t hop;            /* frames per energy sample; 0 -> ~10 ms */
    float sensitivity;       /* 0..1 */
    float silence_amp;       /* absolute amp floor ~0..1 */
    float min_onset_ms;
    uint8_t rhythm_note;
    uint8_t default_velocity;
} alr_config;

typedef struct alr_event {
    uint32_t onset_frame;
    uint8_t midi;
    uint8_t velocity;
    uint16_t _pad;
    float onset_conf;
} alr_event;

/* Fixed working state — no large PCM window. */
typedef struct alr_state {
    alr_config cfg;
    uint32_t frame;
    uint32_t hop;
    uint32_t hop_fill;
    uint64_t hop_energy_q; /* sum of abs samples scaled */
    float energy_ema;
    float peak_energy;
    float last_onset_energy;
    uint32_t last_onset_frame;
    uint32_t min_onset_frames;
    int have_onset;
    volatile int cancel;
    uint32_t events_emitted;
} alr_state;

void alr_config_defaults(alr_config *c, uint32_t rate, uint16_t channels);
size_t alr_state_bytes(void);
alr_status alr_init(alr_state *s, const alr_config *c);
void alr_cancel(alr_state *s);

/* Feed interleaved int16 frames. May emit 0..out_cap events into out[].
 * *out_count set to emitted. Returns ALR_OK or error. */
alr_status alr_process(alr_state *s, const int16_t *interleaved, uint32_t nframes, alr_event *out,
                       uint32_t out_cap, uint32_t *out_count);

#ifdef __cplusplus
}
#endif
#endif
