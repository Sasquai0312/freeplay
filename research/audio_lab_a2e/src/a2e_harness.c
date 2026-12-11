/* A2E emulator-only harness. Linked by cfw/tools/link.py at an emulator-only address; never part
 * of a firmware image. One fw_operator_new call per lifetime; Route A pool-entry adapter;
 * cooperative stepping of the frozen A2C rhythm engine through the A2D reader/session shell.
 * No .bss/.data, no free, no writes to pool PCM. */
#include "a2d_freestanding.h"
#include "al_rhythm_min.h"

extern void *fw_operator_new(unsigned int size);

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
void a2d_reader_cancel(a2d_reader *r);
void a2d_reader_set_generation(a2d_reader *r, uint32_t g);
size_t a2d_session_bytes(void);
int a2d_session_init(void *s, const alr_config *cfg);
int a2d_session_begin(void *s);
int a2d_session_step(void *s, const int16_t *pcm, uint32_t nframes, alr_event *out, uint32_t out_cap,
                     uint32_t *out_count);
void a2d_session_cancel(void *s);
int a2d_session_finish(void *s);
uint8_t a2d_session_phase(const void *s);

#ifndef A2E_CHUNK
#define A2E_CHUNK 256
#endif
#define A2E_EV_CAP 64
#define A2E_SESSION_MAX 112
#define A2E_MAGIC 0x41324531u

typedef struct a2e_ctx {
    uint32_t magic;
    uint32_t ev_count;
    uint32_t checksum;
    uint32_t chunks;
    int32_t last_status;
    uint32_t frames_read;
    uint32_t channels;
    uint32_t start;
    uint32_t end;
    uint32_t rate;
    uint32_t binds;
    alr_event events[A2E_EV_CAP];
    a2d_reader reader;
    int16_t buf[A2E_CHUNK * 2];
    uint64_t session[A2E_SESSION_MAX / 8];
} a2e_ctx;

enum { A2E_MORE = 0, A2E_DONE = 1, A2E_E_PARAM = -10, A2E_E_ENTRY = -11, A2E_E_SIZE = -12 };

uint32_t a2e_layout(uint32_t which)
{
    switch (which) {
    case 0: return sizeof(a2e_ctx);
    case 1: return (uint32_t)offsetof(a2e_ctx, events);
    case 2: return (uint32_t)offsetof(a2e_ctx, reader);
    case 3: return (uint32_t)offsetof(a2e_ctx, buf);
    case 4: return (uint32_t)offsetof(a2e_ctx, session);
    case 5: return (uint32_t)a2d_session_bytes();
    case 6: return A2E_CHUNK;
    case 7: return A2E_EV_CAP;
    default: return 0;
    }
}

void *a2e_new(void)
{
    a2e_ctx *c;
    if (a2d_session_bytes() > sizeof(((a2e_ctx *)0)->session))
        return 0;
    c = (a2e_ctx *)fw_operator_new(sizeof(a2e_ctx));
    if (!c)
        return 0;
    a2d_memset(c, 0, sizeof(*c));
    c->magic = A2E_MAGIC;
    return c;
}

static uint32_t q15_frame(uint32_t q15, uint32_t frames)
{
    return (uint32_t)(((uint64_t)q15 * frames) >> 15);
}

/* Route A adapter over a stock pool entry (stride 0x38): +0/+4 channel-pointer vector
 * begin/end, +0xc frames, +0x10 rate (float). start/end are Play+ Q15 positions (0..32768). */
int a2e_bind_pool(a2e_ctx *c, const uint8_t *entry, uint32_t start_q15, uint32_t end_q15, uint32_t gen)
{
    const int16_t *const *vb, *const *ve;
    a2d_sample_view v;
    alr_config cfg;
    uint32_t nch, frames;
    float rate;
    if (!c || c->magic != A2E_MAGIC || !entry || start_q15 >= end_q15 || end_q15 > 32768)
        return A2E_E_PARAM;
    vb = *(const int16_t *const *const *)(entry + 0);
    ve = *(const int16_t *const *const *)(entry + 4);
    frames = *(const uint32_t *)(entry + 0xc);
    a2d_memcpy(&rate, entry + 0x10, 4);
    nch = (uint32_t)(ve - vb);
    if (nch < 1 || nch > 2 || !frames || !(rate >= 8000.0f && rate <= 192000.0f))
        return A2E_E_ENTRY;
    a2d_memset(&v, 0, sizeof v);
    v.ch0 = vb[0];
    v.ch1 = nch > 1 ? vb[1] : 0;
    v.channels = nch;
    v.frames = frames;
    v.rate = (uint32_t)rate;
    v.start = q15_frame(start_q15, frames);
    v.end = end_q15 >= 32768 ? frames : q15_frame(end_q15, frames);
    if (v.end <= v.start)
        return A2E_E_PARAM;
    if (a2d_reader_init(&c->reader, &v) != 0)
        return A2E_E_ENTRY;
    c->reader.expect_generation = gen;
    c->reader.generation = gen;
    alr_config_defaults(&cfg, v.rate, (uint16_t)nch);
    if (a2d_session_init(c->session, &cfg) != 0 || a2d_session_begin(c->session) != 0)
        return A2E_E_PARAM;
    c->ev_count = 0;
    c->checksum = 2166136261u;
    c->chunks = 0;
    c->frames_read = 0;
    c->last_status = 0;
    c->channels = nch;
    c->start = v.start;
    c->end = v.end;
    c->rate = v.rate;
    c->binds++;
    return 0;
}

int a2e_step(a2e_ctx *c, uint32_t max_chunks)
{
    uint32_t k;
    if (!c || c->magic != A2E_MAGIC)
        return A2E_E_PARAM;
    for (k = 0; k < max_chunks; k++) {
        uint32_t nf = A2E_CHUNK, g = 0, i, n;
        int st = a2d_reader_read(&c->reader, c->buf, &nf);
        if (st != 0) {
            a2d_session_cancel(c->session);
            a2d_session_finish(c->session);
            c->last_status = st;
            return st;
        }
        if (!nf) {
            a2d_session_finish(c->session);
            c->last_status = A2E_DONE;
            return A2E_DONE;
        }
        n = nf * c->channels;
        for (i = 0; i < n; i++) {
            c->checksum ^= (uint16_t)c->buf[i];
            c->checksum *= 16777619u;
        }
        st = a2d_session_step(c->session, c->buf, nf, c->events + c->ev_count, A2E_EV_CAP - c->ev_count, &g);
        if (st != 0) {
            a2d_session_finish(c->session);
            c->last_status = st;
            return st;
        }
        c->ev_count += g;
        c->frames_read += nf;
        c->chunks++;
    }
    return A2E_MORE;
}

void a2e_invalidate(a2e_ctx *c)
{
    if (c && c->magic == A2E_MAGIC)
        a2d_reader_set_generation(&c->reader, c->reader.generation + 1);
}

void a2e_cancel(a2e_ctx *c)
{
    if (c && c->magic == A2E_MAGIC) {
        a2d_reader_cancel(&c->reader);
        a2d_session_cancel(c->session);
    }
}

int a2e_phase(const a2e_ctx *c)
{
    return c ? a2d_session_phase(c->session) : -1;
}
