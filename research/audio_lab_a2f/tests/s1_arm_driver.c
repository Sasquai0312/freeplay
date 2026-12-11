/* Thumb-2 driver for the S1 ARM differential (tests/s1_arm_unicorn.py). Linked once with the frozen
 * engine (+ corrected A2E helpers) and once with the S1 engine; never part of a firmware image. */
#include "al_rhythm_min.h"

typedef struct drv_job {
    const int16_t *pcm;
    uint32_t frames, chunk, out_cap;
    int32_t cancel_at;
    uint32_t rate;
    uint16_t channels, hop;
    float sensitivity;
    alr_state *st;
    alr_event *out;
    int32_t init_status, status;
    uint32_t total, calls;
} drv_job;

void drv_run(drv_job *j)
{
    alr_config c;
    uint32_t pos = 0;
    alr_config_defaults(&c, j->rate, j->channels);
    c.hop = j->hop;
    c.sensitivity = j->sensitivity;
    j->status = 0;
    j->total = 0;
    j->calls = 0;
    j->init_status = alr_init(j->st, &c);
    while (j->init_status == ALR_OK && pos < j->frames) {
        uint32_t take = j->frames - pos < j->chunk ? j->frames - pos : j->chunk, got = 0;
        if (j->cancel_at >= 0 && j->calls == (uint32_t)j->cancel_at)
            alr_cancel(j->st);
        j->status = alr_process(j->st, j->pcm + pos * c.channels, take, j->out + j->total, j->out_cap - j->total, &got);
        j->calls++;
        if (j->status != ALR_OK)
            break;
        j->total += got;
        pos += take;
    }
}
