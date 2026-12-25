/* Scripted capture session shared by the host digest and the ARM harness. */
#ifndef CAP2B_SESSION_H
#define CAP2B_SESSION_H

#include "../cap1/cap1.h"

static inline int cap2b_run_frames(struct cap1 *e, uint32_t frames, int16_t tag)
{
    int16_t l[CAP1_BLOCK];
    int16_t r[CAP1_BLOCK];
    uint32_t done = 0;
    while (done < frames) {
        uint32_t n = frames - done;
        if (n > CAP1_BLOCK)
            n = CAP1_BLOCK;
        for (uint32_t i = 0; i < n; i++) {
            l[i] = (int16_t)(tag + (int16_t)((done + i) & 255u));
            r[i] = (int16_t)(-l[i]);
        }
        if (cap1_callback(e, l, r, n) != CAP1_OK)
            return -1;
        done += n;
    }
    return 0;
}

/* 120 BPM: one bar to the punch boundary, then one 4-bar pass, then KEEP. */
static inline int cap2b_session(struct cap1 *e, void *mem, uint32_t bytes, uint32_t *digest_out)
{
    uint32_t gen = 0;
    uint8_t idx = 0;
    int16_t l = 0, r = 0;
    if (cap1_prepare(e, mem, bytes, CAP1_GUARD_FRAMES) != CAP1_OK)
        return 1;
    if (cap1_arm(e, 120000u) != CAP1_OK)
        return 2;
    if (cap1_set_transport(e, 1) != CAP1_OK)
        return 3;
    if (cap1_punch_in(e) != CAP1_OK)
        return 4;
    if (cap2b_run_frames(e, 88200u + 1u, 11) != 0)
        return 5;
    if (cap2b_run_frames(e, 88200u * 4u, 11) != 0)
        return 6;
    if (!e->have_completed || e->loops != 1u)
        return 7;
    if (cap1_buffer(e, e->completed_idx)->frames != 352800u)
        return 8;
    if (cap1_keep(e) != CAP1_OK)
        return 9;
    if (cap1_reader_acquire(e, 1, &gen, &idx) != CAP1_OK)
        return 10;
    if (cap1_reader_sample(e, idx, gen, 0, &l, &r) != CAP1_OK)
        return 11;
    if (cap1_reader_release(e, idx, gen) != CAP1_OK)
        return 12;
    if (digest_out)
        *digest_out = cap1_digest(e);
    return 0;
}

#endif
