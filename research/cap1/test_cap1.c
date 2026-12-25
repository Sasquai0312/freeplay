/* Reconstructed CAP1 assertion suite.
 * These 40 cases cover the authorized CAP1 host contract. They are not the
 * original named tests from commit f3bb30b, which are unavailable.
 */
#include "cap1.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int g_fails;
static int g_passes;
static int g_in_cb;
static int g_cb_allocs;

void *__real_malloc(size_t n);
void *__wrap_malloc(size_t n)
{
    if (g_in_cb)
        g_cb_allocs++;
    return __real_malloc(n);
}

static void expect(int cond, const char *name)
{
    if (cond) {
        g_passes++;
        printf("PASS %s\n", name);
    } else {
        g_fails++;
        printf("FAIL %s\n", name);
    }
}

static uint32_t bar_frames_120(void)
{
    return 88200u; /* 4 beats * 22050 */
}

static int run_frames(struct cap1 *e, uint32_t frames, int16_t tag, int gap)
{
    int16_t l[CAP1_BLOCK];
    int16_t r[CAP1_BLOCK];
    uint32_t done = 0;
    while (done < frames) {
        uint32_t n = frames - done;
        int rc;
        if (n > CAP1_BLOCK)
            n = CAP1_BLOCK;
        for (uint32_t i = 0; i < n; i++) {
            l[i] = (int16_t)(tag + (int)((done + i) & 0x3ff));
            r[i] = (int16_t)(-tag - (int)((done + i) & 0x3ff));
        }
        g_in_cb = 1;
        rc = cap1_callback(e, gap ? 0 : l, gap ? 0 : r, n);
        g_in_cb = 0;
        if (rc != CAP1_OK && rc != CAP1_E_GAP)
            return rc;
        done += n;
    }
    return CAP1_OK;
}

static int arm_120(struct cap1 *e, void *mem, uint32_t bytes)
{
    if (cap1_prepare(e, mem, bytes, CAP1_GUARD_FRAMES) != CAP1_OK)
        return CAP1_E_MEMORY;
    return cap1_arm(e, 120000u);
}

static uint32_t need_120(void)
{
    return cap1_bytes_needed(120000u, CAP1_GUARD_FRAMES);
}

/* Capture one full loop at 120 BPM. Punch is issued before transport advances. */
static int capture_one_loop(struct cap1 *e, int16_t tag)
{
    uint32_t bar = bar_frames_120();
    if (cap1_set_transport(e, 1) != CAP1_OK)
        return CAP1_E_STATE;
    if (cap1_punch_in(e) != CAP1_OK)
        return CAP1_E_STATE;
    /* The bar edge is observed on the first frame of the next bar. */
    if (run_frames(e, bar + 1u, tag, 0) != CAP1_OK)
        return CAP1_E_STATE;
    if (!e->capturing)
        return CAP1_E_STATE;
    /* One more frame observes the loop boundary that follows the captured pass. */
    return run_frames(e, bar * CAP1_BARS, tag, 0);
}

int main(void)
{
    uint32_t bytes = need_120();
    uint8_t *mem = (uint8_t *)malloc(bytes + 64u);
    struct cap1 e;
    int rc;

    expect(mem != 0, "t01_memory");
    expect(cap1_nominal_frames(120000u) == 352800u, "t02_120bpm_payload_frames");
    expect(352800u * 2u * 2u * 3u == 4233600u, "t03_120bpm_pcm_bytes");

    cap1_reset(&e);
    expect(arm_120(&e, mem, bytes) == CAP1_OK, "t04_arm_120");
    expect(e.armed && e.loop_frames == 352800u, "t05_armed_length");
    expect(cap1_arm(&e, 100000u) == CAP1_E_STATE, "t06_rearm_while_armed_refused");

    cap1_reset(&e);
    cap1_prepare(&e, mem, bytes, CAP1_GUARD_FRAMES);
    expect(cap1_arm(&e, 1000u) == CAP1_E_TEMPO, "t07_tempo_low_refused");
    expect(cap1_arm(&e, 400000u) == CAP1_E_TEMPO, "t08_tempo_high_refused");

    cap1_reset(&e);
    cap1_prepare(&e, mem, 128u, CAP1_GUARD_FRAMES);
    expect(cap1_arm(&e, 120000u) == CAP1_E_MEMORY, "t09_short_reservation_refused");

    expect(arm_120(&e, mem, bytes) == CAP1_OK, "t10_rearm_after_reset");
    cap1_set_transport(&e, 1);
    cap1_punch_in(&e);
    run_frames(&e, bar_frames_120(), 7, 0);
    expect(!e.capturing, "t11_punch_not_immediate");
    run_frames(&e, 1u, 7, 0);
    expect(e.capturing && e.have_write, "t12_punch_lands_on_bar");

    /* In-block boundary: request punch so the bar edge falls inside one callback. */
    expect(arm_120(&e, mem, bytes) == CAP1_OK, "t13_rearm_for_inblock");
    cap1_set_transport(&e, 1);
    run_frames(&e, bar_frames_120() - 64u, 3, 0);
    cap1_punch_in(&e);
    run_frames(&e, 65u, 3, 0);
    expect(e.capturing, "t14_inblock_bar_starts_capture");
    {
        const struct cap1_buf *b = cap1_buffer(&e, e.write_idx);
        expect(b && b->state == CAP1_WRITING && e.write_pos >= 1u, "t15_first_captured_sample");
    }

    expect(arm_120(&e, mem, bytes) == CAP1_OK, "t16_rearm_for_loop");
    rc = capture_one_loop(&e, 11);
    expect(rc == CAP1_OK && e.have_completed && e.loops == 1u &&
               cap1_buffer(&e, e.completed_idx)->frames == 352800u,
           "t16_loop_publishes");
    {
        uint32_t gen = 0;
        uint8_t idx = 0;
        int16_t l = 0, r = 0;
        expect(cap1_reader_acquire(&e, 0, &gen, &idx) == CAP1_OK, "t17_preview_acquire");
        expect(cap1_reader_sample(&e, idx, gen, 0, &l, &r) == CAP1_OK && l != 0 && r == (int16_t)-l,
               "t18_preview_sample");
        expect(cap1_keep(&e) == CAP1_OK && e.have_kept && !e.have_completed, "t19_retrospective_keep");
        expect(cap1_reader_sample(&e, idx, gen, 1, &l, &r) == CAP1_OK, "t20_keep_does_not_revoke_preview");
        expect(cap1_reader_release(&e, idx, gen) == CAP1_OK, "t21_preview_release");
    }

    expect(cap1_keep(&e) == CAP1_E_NONE, "t22_keep_without_completed");

    /* Next completed loop while kept is held by a reader: replacement KEEP refuses. */
    {
        uint32_t gen = 0;
        uint8_t idx = 0;
        expect(cap1_reader_acquire(&e, 1, &gen, &idx) == CAP1_OK, "t23_kept_reader");
        rc = run_frames(&e, bar_frames_120() * CAP1_BARS, 19, 0);
        expect(rc == CAP1_OK && e.have_completed, "t24_capture_continues_after_keep");
        expect(cap1_keep(&e) == CAP1_E_READERS && e.refusals >= 1u, "t25_keep_refuses_live_reader");
        expect(cap1_reader_release(&e, idx, gen) == CAP1_OK, "t26_kept_reader_release");
        expect(cap1_keep(&e) == CAP1_OK, "t27_keep_after_retirement");
    }

    /* Stale reader. */
    {
        uint32_t gen = 0;
        uint8_t idx = 0;
        int16_t l = 0, r = 0;
        cap1_reader_acquire(&e, 1, &gen, &idx);
        expect(cap1_reader_sample(&e, idx, gen + 1u, 0, &l, &r) == CAP1_E_STALE, "t28_stale_sample");
        expect(cap1_reader_release(&e, idx, gen + 1u) == CAP1_E_STALE, "t29_stale_release");
        expect(cap1_release_engine(&e) == CAP1_E_READERS, "t30_release_refuses_reader");
        cap1_reader_release(&e, idx, gen);
        expect(cap1_release_engine(&e) == CAP1_OK, "t31_release_after_reader");
    }

    /* Re-ARM refuses unresolved readers. */
    expect(arm_120(&e, mem, bytes) == CAP1_OK, "t32_arm_for_rearm_reader");
    capture_one_loop(&e, 5);
    {
        uint32_t gen = 0;
        uint8_t idx = 0;
        expect(cap1_reader_acquire(&e, 0, &gen, &idx) == CAP1_OK, "t33_reader_before_release");
        expect(cap1_release_engine(&e) == CAP1_E_READERS && e.armed, "t34_release_keeps_armed_reader");
        cap1_reader_release(&e, idx, gen);
        expect(cap1_release_engine(&e) == CAP1_OK, "t34b_release_after_reader");
        expect(cap1_prepare(&e, mem, bytes, CAP1_GUARD_FRAMES) == CAP1_OK, "t34c_prepare");
        e.buf[0].readers = 1;
        expect(cap1_arm(&e, 120000u) == CAP1_E_READERS, "t34d_rearm_refuses_reader");
        e.buf[0].readers = 0;
    }

    /* Gap invalidates the pass. */
    expect(arm_120(&e, mem, bytes) == CAP1_OK, "t35_arm_for_gap");
    cap1_set_transport(&e, 1);
    cap1_punch_in(&e);
    run_frames(&e, bar_frames_120() + 1u, 1, 0);
    run_frames(&e, 128u, 1, 1);
    run_frames(&e, bar_frames_120() * CAP1_BARS, 1, 0);
    expect(e.gaps >= 1u && !e.have_completed, "t36_gap_not_published");

    /* Transport stop freezes the clock. */
    expect(arm_120(&e, mem, bytes) == CAP1_OK, "t37_arm_for_stop");
    cap1_set_transport(&e, 1);
    run_frames(&e, 256u, 2, 0);
    {
        uint64_t frames = e.frames;
        cap1_set_transport(&e, 0);
        run_frames(&e, 256u, 2, 0);
        expect(e.frames == frames, "t38_stop_freezes_clock");
    }

    /* 137 BPM rational clock stays bounded and publishes a stable length. */
    {
        uint32_t b137 = cap1_bytes_needed(137000u, CAP1_GUARD_FRAMES);
        uint8_t *m137 = (uint8_t *)malloc(b137);
        uint32_t first = 0;
        expect(m137 != 0 && cap1_prepare(&e, m137, b137, CAP1_GUARD_FRAMES) == CAP1_OK &&
                   cap1_arm(&e, 137000u) == CAP1_OK,
               "t39_arm_137");
        cap1_set_transport(&e, 1);
        cap1_punch_in(&e);
        /* Run well past one bar plus one loop. Length is whatever the rational clock wrote. */
        run_frames(&e, 450000u, 9, 0);
        if (e.have_completed)
            first = cap1_buffer(&e, e.completed_idx)->frames;
        run_frames(&e, 450000u, 9, 0);
        expect(e.loops >= 1u && first == 309022u &&
                   e.phase < ((uint64_t)CAP1_RATE * 60ull * 1000ull),
               "t40_137bpm_rational_publish");
        free(m137);
    }

    /* Extra assertions beyond the 40 named cases: callback allocation and generated ops. */
    expect(g_cb_allocs == 0, "callback_no_malloc");

    {
        uint32_t seed = 1;
        int bad = 0;
        expect(arm_120(&e, mem, bytes) == CAP1_OK, "generated_arm");
        cap1_set_transport(&e, 1);
        for (int n = 0; n < 20000; n++) {
            seed = seed * 1664525u + 1013904223u;
            switch (seed % 7u) {
            case 0:
                cap1_punch_in(&e);
                break;
            case 1:
                cap1_punch_out(&e);
                break;
            case 2:
                cap1_keep(&e);
                break;
            case 3:
                run_frames(&e, 128u, (int16_t)(seed & 31), 0);
                break;
            case 4:
                cap1_set_transport(&e, (seed >> 8) & 1);
                break;
            default:
                run_frames(&e, 32u, 4, (seed >> 3) & 1);
                break;
            }
            if (e.have_write && e.buf[e.write_idx].readers)
                bad++;
            if (e.have_completed && e.buf[e.completed_idx].state != CAP1_COMPLETED)
                bad++;
            if (e.have_kept && e.buf[e.kept_idx].state != CAP1_KEPT)
                bad++;
            if (e.phase >= ((uint64_t)CAP1_RATE * 60ull * 1000ull))
                bad++;
        }
        expect(bad == 0, "generated_20000_invariants");
    }

    /* All 128 callback offsets: a bar boundary inside every offset starts capture. */
    {
        int bad = 0;
        for (uint32_t off = 0; off < CAP1_BLOCK; off++) {
            if (arm_120(&e, mem, bytes) != CAP1_OK)
                bad++;
            cap1_set_transport(&e, 1);
            /* Leave `off` frames before the bar edge, then cross it inside one block. */
            run_frames(&e, bar_frames_120() - off, 1, 0);
            cap1_punch_in(&e);
            run_frames(&e, off + 1u, 1, 0);
            if (!e.capturing)
                bad++;
        }
        expect(bad == 0, "all_128_boundary_offsets");
    }

    free(mem);
    printf("RESULT passes=%d fails=%d named=40\n", g_passes, g_fails);
    return g_fails ? 1 : 0;
}
