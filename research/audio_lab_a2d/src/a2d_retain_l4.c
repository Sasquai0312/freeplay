/* L4 retention: L3 + diagnostic event sink (no MIDI Apply / UI). */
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

typedef struct a2d_diag_event {
    uint32_t onset_frame;
    uint8_t midi;
    uint8_t velocity;
    uint16_t _pad;
    float conf;
} a2d_diag_event;

uint32_t a2d_diag_pack(const alr_event *in, uint32_t n, a2d_diag_event *out, uint32_t cap)
{
    uint32_t i, m = n < cap ? n : cap;
    for (i = 0; i < m; i++) {
        out[i].onset_frame = in[i].onset_frame;
        out[i].midi = in[i].midi;
        out[i].velocity = in[i].velocity;
        out[i]._pad = 0;
        out[i].conf = in[i].onset_conf;
    }
    return m;
}

uint32_t a2d_rhythm_probe(void)
{
    unsigned char session[512];
    static const int16_t silence[128];
    a2d_sample_view v;
    a2d_reader r;
    alr_config cfg;
    alr_event ev[8];
    a2d_diag_event diag[8];
    int16_t buf[64];
    uint32_t n = 32, got = 0, packed;
    alr_config_defaults(&cfg, 44100, 1);
    if (a2d_session_init(session, &cfg) != 0)
        return 0;
    a2d_session_begin(session);
    a2d_memset(&v, 0, sizeof(v));
    v.ch0 = silence;
    v.channels = 1;
    v.frames = 128;
    v.rate = 44100;
    a2d_reader_init(&r, &v);
    a2d_reader_read(&r, buf, &n);
    a2d_session_step(session, buf, n, ev, 8, &got);
    packed = a2d_diag_pack(ev, got, diag, 8);
    a2d_session_finish(session);
    return packed + (uint32_t)sizeof(a2d_diag_event);
}
