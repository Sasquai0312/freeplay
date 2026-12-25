#include "cap1.h"

#define BEAT_NUM ((uint64_t)CAP1_RATE * 60ull * 1000ull)

static void wipe(void *p, uint32_t n)
{
    uint8_t *b = (uint8_t *)p;
    while (n--)
        *b++ = 0;
}

static uint32_t div64_32(uint64_t n, uint32_t d)
{
    uint64_t q = 0;
    uint64_t bit = 1;
    uint64_t dd = d;
    if (!d)
        return 0;
    while ((dd << 1) > dd && (dd << 1) <= n) {
        dd <<= 1;
        bit <<= 1;
    }
    while (bit) {
        if (n >= dd) {
            n -= dd;
            q += bit;
        }
        dd >>= 1;
        bit >>= 1;
    }
    return (uint32_t)q;
}

uint32_t cap1_nominal_frames(uint32_t bpm_milli)
{
    uint64_t beats = (uint64_t)CAP1_BARS * CAP1_BEATS_PER_BAR;
    if (!bpm_milli)
        return 0;
    return div64_32(beats * CAP1_RATE * 60ull * 1000ull, bpm_milli);
}

uint32_t cap1_bytes_needed(uint32_t bpm_milli, uint32_t guard)
{
    uint32_t frames = cap1_nominal_frames(bpm_milli) + 2u;
    return CAP1_BUFFERS * 2u * (frames + 2u * guard) * 2u;
}

void cap1_reset(struct cap1 *e)
{
    wipe(e, (uint32_t)sizeof(*e));
    e->write_idx = 0xff;
    e->completed_idx = 0xff;
    e->kept_idx = 0xff;
}

static int any_reader(const struct cap1 *e)
{
    for (uint8_t i = 0; i < CAP1_BUFFERS; i++)
        if (e->buf[i].readers)
            return 1;
    return 0;
}

static int find_free(const struct cap1 *e)
{
    for (uint8_t i = 0; i < CAP1_BUFFERS; i++)
        if (e->buf[i].state == CAP1_FREE && e->buf[i].readers == 0)
            return (int)i;
    return -1;
}

static void paint_guards(struct cap1 *e, uint8_t idx)
{
    struct cap1_buf *b = &e->buf[idx];
    uint32_t g = e->guard;
    uint32_t tail = g + e->capacity;
    for (uint32_t i = 0; i < g; i++) {
        b->ch[0][i] = 0;
        b->ch[1][i] = 0;
        b->ch[0][tail + i] = 0;
        b->ch[1][tail + i] = 0;
    }
}

int cap1_prepare(struct cap1 *e, void *mem, uint32_t bytes, uint32_t guard)
{
    if (!e || !mem || guard < 4u)
        return CAP1_E_MEMORY;
    cap1_reset(e);
    e->mem = (uint8_t *)mem;
    e->mem_bytes = bytes;
    e->guard = guard;
    return CAP1_OK;
}

int cap1_arm(struct cap1 *e, uint32_t bpm_milli)
{
    uint32_t frames;
    uint32_t stride;
    uint32_t need;
    uint8_t *p;

    if (!e || !e->mem || !e->guard)
        return CAP1_E_STATE;
    if (e->armed)
        return CAP1_E_STATE;
    if (any_reader(e))
        return CAP1_E_READERS;
    if (bpm_milli < 20000u || bpm_milli > 300000u)
        return CAP1_E_TEMPO;

    frames = cap1_nominal_frames(bpm_milli) + 2u;
    if (frames < CAP1_BLOCK)
        return CAP1_E_TEMPO;
    stride = (frames + 2u * e->guard) * 2u;
    need = CAP1_BUFFERS * 2u * stride;
    if (e->mem_bytes < need)
        return CAP1_E_MEMORY;

    p = e->mem;
    e->capacity = frames;
    e->loop_frames = cap1_nominal_frames(bpm_milli);
    e->bpm_milli = bpm_milli;
    for (uint8_t i = 0; i < CAP1_BUFFERS; i++) {
        e->buf[i].ch[0] = (int16_t *)p;
        p += stride;
        e->buf[i].ch[1] = (int16_t *)p;
        p += stride;
        e->buf[i].state = CAP1_FREE;
        e->buf[i].readers = 0;
        e->buf[i].valid = 0;
        e->buf[i].gapped = 0;
        e->buf[i].frames = 0;
        e->buf[i].gen++;
        if (e->buf[i].gen == 0)
            e->buf[i].gen = 1;
        paint_guards(e, i);
    }
    e->phase = 0;
    e->beats = 0;
    e->frames = 0;
    e->epoch++;
    e->write_pos = 0;
    e->armed = 1;
    e->capturing = 0;
    e->pending_in = 0;
    e->pending_out = 0;
    e->transport = 0;
    e->bar_edge = 0;
    e->have_write = 0;
    e->have_completed = 0;
    e->have_kept = 0;
    e->write_idx = 0xff;
    e->completed_idx = 0xff;
    e->kept_idx = 0xff;
    e->fault = 0;
    e->gaps = 0;
    e->keeps = 0;
    e->refusals = 0;
    e->loops = 0;
    e->callback_calls = 0;
    return CAP1_OK;
}

int cap1_release_engine(struct cap1 *e)
{
    if (!e || !e->armed)
        return CAP1_E_STATE;
    if (any_reader(e))
        return CAP1_E_READERS;
    e->armed = 0;
    e->capturing = 0;
    e->pending_in = 0;
    e->pending_out = 0;
    e->have_write = 0;
    e->have_completed = 0;
    e->have_kept = 0;
    for (uint8_t i = 0; i < CAP1_BUFFERS; i++) {
        e->buf[i].state = CAP1_FREE;
        e->buf[i].valid = 0;
        e->buf[i].frames = 0;
    }
    return CAP1_OK;
}

int cap1_set_transport(struct cap1 *e, int running)
{
    if (!e || !e->armed)
        return CAP1_E_STATE;
    e->transport = running ? 1 : 0;
    return CAP1_OK;
}

int cap1_punch_in(struct cap1 *e)
{
    if (!e || !e->armed || e->fault)
        return CAP1_E_STATE;
    e->pending_in = 1;
    e->pending_out = 0;
    return CAP1_OK;
}

int cap1_punch_out(struct cap1 *e)
{
    if (!e || !e->armed)
        return CAP1_E_STATE;
    e->pending_out = 1;
    e->pending_in = 0;
    return CAP1_OK;
}

static void drop_write(struct cap1 *e)
{
    if (!e->have_write)
        return;
    e->buf[e->write_idx].state = CAP1_FREE;
    e->buf[e->write_idx].valid = 0;
    e->buf[e->write_idx].frames = 0;
    e->buf[e->write_idx].gapped = 0;
    e->buf[e->write_idx].gen++;
    e->have_write = 0;
    e->write_idx = 0xff;
    e->write_pos = 0;
    e->capturing = 0;
}

static int start_write(struct cap1 *e)
{
    int idx = find_free(e);
    if (idx < 0) {
        e->refusals++;
        e->fault = CAP1_E_MEMORY;
        e->capturing = 0;
        return CAP1_E_MEMORY;
    }
    e->write_idx = (uint8_t)idx;
    e->have_write = 1;
    e->write_pos = 0;
    e->buf[idx].state = CAP1_WRITING;
    e->buf[idx].valid = 0;
    e->buf[idx].gapped = 0;
    e->buf[idx].frames = 0;
    e->buf[idx].gen++;
    e->capturing = 1;
    e->capture_beat0 = e->beats;
    paint_guards(e, (uint8_t)idx);
    return CAP1_OK;
}

static int publish(struct cap1 *e)
{
    struct cap1_buf *w;
    if (!e->have_write)
        return CAP1_E_STATE;
    w = &e->buf[e->write_idx];
    if (w->gapped || e->write_pos == 0) {
        drop_write(e);
        return start_write(e) == CAP1_OK ? CAP1_E_GAP : CAP1_E_MEMORY;
    }
    if (e->have_completed) {
        struct cap1_buf *c = &e->buf[e->completed_idx];
        if (c->readers) {
            e->refusals++;
            e->fault = CAP1_E_READERS;
            drop_write(e);
            return CAP1_E_READERS;
        }
        c->state = CAP1_FREE;
        c->valid = 0;
        c->frames = 0;
        c->gen++;
        e->have_completed = 0;
        e->completed_idx = 0xff;
    }
    w->frames = e->write_pos;
    w->valid = 1;
    w->state = CAP1_COMPLETED;
    paint_guards(e, e->write_idx);
    e->completed_idx = e->write_idx;
    e->have_completed = 1;
    e->have_write = 0;
    e->write_idx = 0xff;
    e->write_pos = 0;
    e->loops++;
    return start_write(e);
}

int cap1_keep(struct cap1 *e)
{
    struct cap1_buf *c;
    if (!e || !e->armed)
        return CAP1_E_STATE;
    if (!e->have_completed)
        return CAP1_E_NONE;
    c = &e->buf[e->completed_idx];
    if (!c->valid || c->gapped)
        return CAP1_E_GAP;
    if (e->have_kept) {
        struct cap1_buf *k = &e->buf[e->kept_idx];
        if (k->readers) {
            e->refusals++;
            return CAP1_E_READERS;
        }
        k->state = CAP1_FREE;
        k->valid = 0;
        k->frames = 0;
        k->gen++;
        e->have_kept = 0;
        e->kept_idx = 0xff;
    }
    c->state = CAP1_KEPT;
    e->kept_idx = e->completed_idx;
    e->have_kept = 1;
    e->have_completed = 0;
    e->completed_idx = 0xff;
    e->keeps++;
    return CAP1_OK;
}

static int on_bar(struct cap1 *e)
{
    if (e->pending_out) {
        e->pending_out = 0;
        drop_write(e);
        return CAP1_OK;
    }
    if (e->pending_in && !e->capturing && !e->fault)
        {
            e->pending_in = 0;
            return start_write(e);
        }
    return CAP1_OK;
}

int cap1_callback(struct cap1 *e, const int16_t *l, const int16_t *r, uint32_t n)
{
    int gap;
    if (!e || !e->armed)
        return CAP1_E_STATE;
    e->callback_calls++;
    if (!e->transport || e->fault)
        return e->fault ? (int)e->fault : CAP1_OK;
    gap = (!l || !r);
    if (gap)
        e->gaps++;
    for (uint32_t i = 0; i < n; i++) {
        if (e->bar_edge) {
            /* A loop boundary publishes the pass that just finished. A punch-in
             * that starts on this same boundary must not publish an empty pass.
             * The edge is latched when the rational beat counter crosses a bar,
             * including fractional tempos whose phase remainder is not zero. */
            uint8_t was_capturing = e->capturing;
            int rc;
            e->bar_edge = 0;
            rc = on_bar(e);
            if (rc != CAP1_OK)
                return rc;
            if (was_capturing && e->beats - e->capture_beat0 == (CAP1_BARS * CAP1_BEATS_PER_BAR)) {
                rc = publish(e);
                if (rc != CAP1_OK && rc != CAP1_E_GAP)
                    return rc;
            }
        }
        if (e->capturing && e->have_write) {
            struct cap1_buf *w = &e->buf[e->write_idx];
            if (e->write_pos >= e->capacity) {
                e->fault = CAP1_E_MEMORY;
                return CAP1_E_MEMORY;
            }
            w->ch[0][e->guard + e->write_pos] = gap ? 0 : l[i];
            w->ch[1][e->guard + e->write_pos] = gap ? 0 : r[i];
            if (gap)
                w->gapped = 1;
            e->write_pos++;
        }
        e->frames++;
        e->phase += e->bpm_milli;
        if (e->phase >= BEAT_NUM) {
            e->phase -= BEAT_NUM;
            e->beats++;
            if ((e->beats % CAP1_BEATS_PER_BAR) == 0)
                e->bar_edge = 1;
        }
    }
    return CAP1_OK;
}

int cap1_reader_acquire(struct cap1 *e, int kept, uint32_t *gen_out, uint8_t *idx_out)
{
    uint8_t idx;
    struct cap1_buf *b;
    if (!e || !e->armed)
        return CAP1_E_STATE;
    if (kept) {
        if (!e->have_kept)
            return CAP1_E_NONE;
        idx = e->kept_idx;
    } else {
        if (!e->have_completed)
            return CAP1_E_NONE;
        idx = e->completed_idx;
    }
    b = &e->buf[idx];
    if (!b->valid)
        return CAP1_E_NONE;
    b->readers++;
    if (gen_out)
        *gen_out = b->gen;
    if (idx_out)
        *idx_out = idx;
    return CAP1_OK;
}

int cap1_reader_release(struct cap1 *e, uint8_t idx, uint32_t gen)
{
    struct cap1_buf *b;
    if (!e || idx >= CAP1_BUFFERS)
        return CAP1_E_STATE;
    b = &e->buf[idx];
    if (b->gen != gen)
        return CAP1_E_STALE;
    if (!b->readers)
        return CAP1_E_STATE;
    b->readers--;
    return CAP1_OK;
}

int cap1_reader_sample(const struct cap1 *e, uint8_t idx, uint32_t gen, uint32_t frame,
                       int16_t *l, int16_t *r)
{
    const struct cap1_buf *b;
    if (!e || idx >= CAP1_BUFFERS)
        return CAP1_E_STATE;
    b = &e->buf[idx];
    if (b->gen != gen)
        return CAP1_E_STALE;
    if (!b->valid || frame >= b->frames)
        return CAP1_E_NONE;
    if (l)
        *l = b->ch[0][e->guard + frame];
    if (r)
        *r = b->ch[1][e->guard + frame];
    return CAP1_OK;
}

const struct cap1_buf *cap1_buffer(const struct cap1 *e, uint8_t idx)
{
    if (!e || idx >= CAP1_BUFFERS)
        return 0;
    return &e->buf[idx];
}

uint32_t cap1_digest(const struct cap1 *e)
{
    uint32_t h = 2166136261u;
    if (!e)
        return 0;
    h ^= e->loops;
    h *= 16777619u;
    h ^= e->keeps;
    h *= 16777619u;
    h ^= (uint32_t)e->beats;
    h *= 16777619u;
    h ^= (uint32_t)e->frames;
    h *= 16777619u;
    h ^= e->gaps;
    h *= 16777619u;
    h ^= e->refusals;
    h *= 16777619u;
    for (uint8_t i = 0; i < CAP1_BUFFERS; i++) {
        const struct cap1_buf *b = &e->buf[i];
        h ^= b->gen;
        h *= 16777619u;
        h ^= b->frames;
        h *= 16777619u;
        h ^= b->state;
        h *= 16777619u;
        h ^= b->valid;
        h *= 16777619u;
        if (b->valid && b->ch[0] && b->frames) {
            h ^= (uint16_t)b->ch[0][e->guard];
            h *= 16777619u;
            h ^= (uint16_t)b->ch[1][e->guard + b->frames - 1u];
            h *= 16777619u;
        }
    }
    return h;
}
