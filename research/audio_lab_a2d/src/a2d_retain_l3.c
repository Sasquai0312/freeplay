/* L3 retention: session lifecycle + rhythm + acquisition. */
#include "a2d_freestanding.h"
#include "al_rhythm_min.h"

typedef struct a2d_sample_view {
    const int16_t *ch0;
    const int16_t *ch1;
    uint32_t channels;
    uint32_t frames;
    uint32_t rate;
    uint32_t start;
    uint32_t end;
} a2d_sample_view;
typedef struct a2d_reader {
    a2d_sample_view view;
    uint32_t pos;
    uint32_t generation;
    uint32_t expect_generation;
    volatile int cancel;
} a2d_reader;
int a2d_reader_init(a2d_reader *r, const a2d_sample_view *v);
int a2d_reader_read(a2d_reader *r, int16_t *interleaved, uint32_t *nframes);

size_t a2d_session_bytes(void);
int a2d_session_init(void *s, const alr_config *cfg);
int a2d_session_begin(void *s);
int a2d_session_step(void *s, const int16_t *pcm, uint32_t nframes, alr_event *out, uint32_t out_cap,
                     uint32_t *out_count);
void a2d_session_cancel(void *s);
int a2d_session_finish(void *s);

uint32_t a2d_rhythm_probe(void)
{
    /* Session object on stack for retention only — production would use verified heap. */
    unsigned char session[512];
    static const int16_t silence[128];
    a2d_sample_view v;
    a2d_reader r;
    alr_config cfg;
    alr_event ev[8];
    int16_t buf[64];
    uint32_t n = 32, got = 0;
    if (a2d_session_bytes() > sizeof(session))
        return 0;
    alr_config_defaults(&cfg, 44100, 1);
    if (a2d_session_init(session, &cfg) != 0)
        return 0;
    if (a2d_session_begin(session) != 0)
        return 0;
    a2d_memset(&v, 0, sizeof(v));
    v.ch0 = silence;
    v.channels = 1;
    v.frames = 128;
    v.rate = 44100;
    if (a2d_reader_init(&r, &v) != 0)
        return 0;
    if (a2d_reader_read(&r, buf, &n) != 0)
        return 0;
    if (a2d_session_step(session, buf, n, ev, 8, &got) != 0)
        return 0;
    a2d_session_cancel(session);
    a2d_session_finish(session);
    /* Second pass — reuse without new alloc. */
    if (a2d_session_begin(session) != 0)
        return 0;
    a2d_session_finish(session);
    return (uint32_t)a2d_session_bytes() + got;
}
