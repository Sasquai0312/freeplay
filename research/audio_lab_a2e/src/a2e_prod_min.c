/* A2E production-shaped wrapper, for linked-size measurement only (dry link, L5).
 * Same behaviour as src/a2e_harness.c without its test instrumentation (checksum, layout
 * query). The context pointer lives in a caller-provided heap slot (e.g. a field of the
 * existing pages state reached through cfw_ram.pages), never in cfw_ram itself. */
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

#ifndef A2E_CHUNK
#define A2E_CHUNK 256
#endif
#ifndef A2E_EV_CAP
#define A2E_EV_CAP 64
#endif
#define A2E_SESSION_MAX 112
#define A2E_MAGIC 0x41324531u

typedef struct a2e_lab {
    uint32_t magic;
    uint32_t ev_count;
    uint32_t channels;
    alr_event events[A2E_EV_CAP];
    a2d_reader reader;
    int16_t buf[A2E_CHUNK * 2];
    uint64_t session[A2E_SESSION_MAX / 8];
} a2e_lab;

a2e_lab *a2e_lab_get(void **slot)
{
    a2e_lab *c;
    if (!slot)
        return 0;
    c = (a2e_lab *)*slot;
    if (c && c->magic == A2E_MAGIC)
        return c;
    c = (a2e_lab *)fw_operator_new(sizeof(a2e_lab));
    if (!c)
        return 0;
    a2d_memset(c, 0, sizeof(*c));
    c->magic = A2E_MAGIC;
    *slot = c;
    return c;
}

int a2e_lab_bind(a2e_lab *c, const uint8_t *entry, uint32_t start_q15, uint32_t end_q15, uint32_t gen)
{
    const int16_t *const *vb, *const *ve;
    a2d_sample_view v;
    alr_config cfg;
    uint32_t nch, frames;
    float rate;
    if (!c || !entry || start_q15 >= end_q15 || end_q15 > 32768)
        return -1;
    vb = *(const int16_t *const *const *)(entry + 0);
    ve = *(const int16_t *const *const *)(entry + 4);
    frames = *(const uint32_t *)(entry + 0xc);
    a2d_memcpy(&rate, entry + 0x10, 4);
    nch = (uint32_t)(ve - vb);
    if (nch < 1 || nch > 2 || !frames || !(rate >= 8000.0f && rate <= 192000.0f))
        return -1;
    v.ch0 = vb[0];
    v.ch1 = nch > 1 ? vb[1] : 0;
    v.channels = nch;
    v.frames = frames;
    v.rate = (uint32_t)rate;
    v.start = (uint32_t)(((uint64_t)start_q15 * frames) >> 15);
    v.end = end_q15 >= 32768 ? frames : (uint32_t)(((uint64_t)end_q15 * frames) >> 15);
    if (v.end <= v.start || a2d_reader_init(&c->reader, &v) != 0)
        return -1;
    c->reader.expect_generation = c->reader.generation = gen;
    alr_config_defaults(&cfg, v.rate, (uint16_t)nch);
    if (a2d_session_init(c->session, &cfg) != 0 || a2d_session_begin(c->session) != 0)
        return -1;
    c->ev_count = 0;
    c->channels = nch;
    return 0;
}

int a2e_lab_step(a2e_lab *c, uint32_t max_chunks)
{
    uint32_t k;
    if (!c)
        return -1;
    for (k = 0; k < max_chunks; k++) {
        uint32_t nf = A2E_CHUNK, g = 0;
        int st = a2d_reader_read(&c->reader, c->buf, &nf);
        if (st == 0 && !nf) {
            a2d_session_finish(c->session);
            return 1;
        }
        if (st == 0)
            st = a2d_session_step(c->session, c->buf, nf, c->events + c->ev_count, A2E_EV_CAP - c->ev_count, &g);
        else
            a2d_session_cancel(c->session);
        if (st != 0) {
            a2d_session_finish(c->session);
            return st;
        }
        c->ev_count += g;
    }
    return 0;
}

void a2e_lab_invalidate(a2e_lab *c)
{
    if (c)
        a2d_reader_set_generation(&c->reader, c->reader.generation + 1);
}

void a2e_lab_cancel(a2e_lab *c)
{
    if (c) {
        a2d_reader_cancel(&c->reader);
        a2d_session_cancel(c->session);
    }
}
