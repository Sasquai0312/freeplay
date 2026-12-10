/* Compact rhythm session shell for linked footprint / ownership design.
 * All buffers caller-provided. No heap calls. No .bss/.data. */
#include "a2d_freestanding.h"
#include "al_rhythm_min.h"

typedef enum a2d_phase {
    A2D_UNINITIALIZED = 0,
    A2D_READY = 1,
    A2D_ANALYZING = 2,
    A2D_COMPLETE = 3,
    A2D_CANCELLED = 4,
    A2D_ERROR = 5
} a2d_phase;

typedef struct a2d_session {
    a2d_phase phase;
    alr_state rhythm;
    uint32_t frames_done;
    uint32_t events_total;
    int last_error;
    uint32_t generation_seen;
} a2d_session;

size_t a2d_session_bytes(void)
{
    return sizeof(a2d_session);
}

int a2d_session_init(a2d_session *s, const alr_config *cfg)
{
    if (!s || !cfg)
        return -1;
    a2d_memset(s, 0, sizeof(*s));
    if (alr_init(&s->rhythm, cfg) != ALR_OK) {
        s->phase = A2D_ERROR;
        s->last_error = -2;
        return -2;
    }
    s->phase = A2D_READY;
    return 0;
}

int a2d_session_begin(a2d_session *s)
{
    if (!s || (s->phase != A2D_READY && s->phase != A2D_COMPLETE && s->phase != A2D_CANCELLED &&
               s->phase != A2D_ERROR))
        return -1;
    /* Re-init rhythm state in place — no new allocation. */
    {
        alr_config cfg = s->rhythm.cfg;
        if (alr_init(&s->rhythm, &cfg) != ALR_OK) {
            s->phase = A2D_ERROR;
            return -2;
        }
    }
    s->frames_done = 0;
    s->events_total = 0;
    s->last_error = 0;
    s->phase = A2D_ANALYZING;
    return 0;
}

int a2d_session_step(a2d_session *s, const int16_t *pcm, uint32_t nframes, alr_event *out,
                     uint32_t out_cap, uint32_t *out_count)
{
    alr_status st;
    if (!s || s->phase != A2D_ANALYZING)
        return -1;
    st = alr_process(&s->rhythm, pcm, nframes, out, out_cap, out_count);
    if (st == ALR_ERR_CANCELLED) {
        s->phase = A2D_CANCELLED;
        s->last_error = (int)st;
        return (int)st;
    }
    if (st != ALR_OK) {
        s->phase = A2D_ERROR;
        s->last_error = (int)st;
        return (int)st;
    }
    s->frames_done += nframes;
    s->events_total += *out_count;
    return 0;
}

void a2d_session_cancel(a2d_session *s)
{
    if (!s)
        return;
    alr_cancel(&s->rhythm);
    if (s->phase == A2D_ANALYZING)
        s->phase = A2D_CANCELLED;
}

int a2d_session_finish(a2d_session *s)
{
    if (!s)
        return -1;
    if (s->phase == A2D_ANALYZING)
        s->phase = A2D_COMPLETE;
    /* Return to READY for reuse without allocating. */
    if (s->phase == A2D_COMPLETE || s->phase == A2D_CANCELLED || s->phase == A2D_ERROR)
        s->phase = A2D_READY;
    return 0;
}

a2d_phase a2d_session_phase(const a2d_session *s)
{
    return s ? s->phase : A2D_UNINITIALIZED;
}
