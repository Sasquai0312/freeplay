/* Portable Capture Lab engine.
 *
 * This is a reconstruction of the authorized CAP1 host contract. The original
 * CAP1 sources and their 40 named tests lived only in unpushed local commits
 * (f3bb30b through b3b9ebd) and are not present in this repository.
 *
 * Freestanding C11. The caller supplies every PCM byte. The audio callback
 * performs no allocation.
 */
#ifndef CAP1_H
#define CAP1_H

#include <stdint.h>

#define CAP1_RATE 44100u
#define CAP1_BLOCK 128u
#define CAP1_BUFFERS 3u
#define CAP1_BARS 4u
#define CAP1_BEATS_PER_BAR 4u
#define CAP1_GUARD_FRAMES 256u

enum cap1_state {
    CAP1_FREE = 0,
    CAP1_WRITING = 1,
    CAP1_COMPLETED = 2,
    CAP1_KEPT = 3
};

enum cap1_err {
    CAP1_OK = 0,
    CAP1_E_STATE = 1,
    CAP1_E_MEMORY = 2,
    CAP1_E_READERS = 3,
    CAP1_E_NONE = 4,
    CAP1_E_STALE = 5,
    CAP1_E_GAP = 6,
    CAP1_E_TEMPO = 7
};

struct cap1_buf {
    int16_t *ch[2];
    uint32_t gen;
    uint32_t frames;
    uint32_t readers;
    uint8_t state;
    uint8_t valid;
    uint8_t gapped;
};

struct cap1 {
    struct cap1_buf buf[CAP1_BUFFERS];
    uint8_t *mem;
    uint32_t mem_bytes;
    uint32_t guard;
    uint32_t capacity;
    uint32_t loop_frames;
    uint32_t bpm_milli;
    uint32_t epoch;
    uint32_t write_pos;
    uint64_t phase;
    uint64_t beats;
    uint64_t capture_beat0;
    uint64_t frames;
    uint8_t armed;
    uint8_t capturing;
    uint8_t pending_in;
    uint8_t pending_out;
    uint8_t transport;
    uint8_t write_idx;
    uint8_t completed_idx;
    uint8_t kept_idx;
    uint8_t have_write;
    uint8_t have_completed;
    uint8_t have_kept;
    uint8_t bar_edge;
    uint8_t fault;
    uint32_t gaps;
    uint32_t keeps;
    uint32_t refusals;
    uint32_t loops;
    uint32_t callback_calls;
};

uint32_t cap1_nominal_frames(uint32_t bpm_milli);
uint32_t cap1_bytes_needed(uint32_t bpm_milli, uint32_t guard);

void cap1_reset(struct cap1 *e);
int cap1_prepare(struct cap1 *e, void *mem, uint32_t bytes, uint32_t guard);
int cap1_arm(struct cap1 *e, uint32_t bpm_milli);
int cap1_release_engine(struct cap1 *e);
int cap1_set_transport(struct cap1 *e, int running);
int cap1_punch_in(struct cap1 *e);
int cap1_punch_out(struct cap1 *e);
int cap1_keep(struct cap1 *e);
int cap1_callback(struct cap1 *e, const int16_t *l, const int16_t *r, uint32_t n);

int cap1_reader_acquire(struct cap1 *e, int kept, uint32_t *gen_out, uint8_t *idx_out);
int cap1_reader_release(struct cap1 *e, uint8_t idx, uint32_t gen);
int cap1_reader_sample(const struct cap1 *e, uint8_t idx, uint32_t gen, uint32_t frame,
                       int16_t *l, int16_t *r);
const struct cap1_buf *cap1_buffer(const struct cap1 *e, uint8_t idx);

/* Digest of published state. Used to compare host and embedded runs. */
uint32_t cap1_digest(const struct cap1 *e);

#endif
