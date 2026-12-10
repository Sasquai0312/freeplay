/* Audio Lab A1 — portable offline PCM → MIDI-compatible event engine.
 * Freestanding-friendly core: no OS, malloc, ML, or firmware calls.
 * Host WAV / CLI / SMF are separate translation units. */
#ifndef AUDIO_LAB_H
#define AUDIO_LAB_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/* ---- status ---------------------------------------------------------------- */
typedef enum al_status {
    AL_OK = 0,
    AL_ERR_PARAM = -1,
    AL_ERR_FORMAT = -2,
    AL_ERR_IO = -3,
    AL_ERR_TRUNCATED = -4,
    AL_ERR_UNSUPPORTED = -5,
    AL_ERR_CAPACITY = -6,
    AL_ERR_CANCELLED = -7,
    AL_ERR_EMPTY = -8,
    AL_ERR_OVERFLOW = -9,
    AL_ERR_INTERNAL = -10
} al_status;

/* ---- analysis mode --------------------------------------------------------- */
typedef enum al_mode {
    AL_MODE_MELODY = 0, /* monophonic pitched notes */
    AL_MODE_RHYTHM = 1  /* unpitched onset events → fixed MIDI note */
} al_mode;

typedef enum al_pitch_algo {
    AL_PITCH_YIN = 0,
    AL_PITCH_NACF = 1
} al_pitch_algo;

typedef enum al_time_map {
    AL_TIME_PRESERVE = 0, /* elapsed source time at destination BPM */
    AL_TIME_FIT = 1       /* scale into pattern length */
} al_time_map;

/* Warning flags on analysis notes */
#define AL_WARN_LOW_PITCH_CONF   (1u << 0)
#define AL_WARN_LOW_ONSET_CONF   (1u << 1)
#define AL_WARN_OCTAVE_CORRECTED (1u << 2)
#define AL_WARN_SHORT_NOTE       (1u << 3)
#define AL_WARN_CLIPPED_INPUT    (1u << 4)
#define AL_WARN_POLYPHONIC_HINT  (1u << 5)
#define AL_WARN_PHASE_CANCEL     (1u << 6)
#define AL_WARN_TRUNCATED_MAP    (1u << 7)
#define AL_WARN_COLLISION        (1u << 8)
#define AL_WARN_PAST_BOUNDARY    (1u << 9)

/* Scratch sizing helpers (float samples). Window must cover min_hz at rate. */
#define AL_WINDOW_MAX 4096u
#define AL_HOP_MAX 1024u
#define AL_CHANNELS_MAX 2u
#define AL_NOTES_MAX 256u
#define AL_ONSETS_MAX 512u
#define AL_READ_FRAMES_MAX 2048u

/* ---- source abstraction (sequential only; no seek required) ---------------- */
typedef struct al_source_info {
    uint32_t sample_rate; /* Hz */
    uint16_t channels;    /* 1 or 2 */
    uint16_t bits;        /* 16 for baseline */
    uint32_t frame_count; /* 0 if unknown */
} al_source_info;

typedef struct al_source al_source;

typedef struct al_source_vt {
    al_status (*info)(void *ctx, al_source_info *out);
    /* Read up to *nframes interleaved int16 frames. Sets *nframes to frames read.
     * Returns AL_OK with *nframes==0 at EOS. */
    al_status (*read)(void *ctx, int16_t *interleaved, uint32_t *nframes);
    int (*cancelled)(void *ctx);
} al_source_vt;

struct al_source {
    const al_source_vt *vt;
    void *ctx;
};

static inline al_status al_source_info_get(const al_source *s, al_source_info *out)
{
    if (!s || !s->vt || !s->vt->info || !out)
        return AL_ERR_PARAM;
    return s->vt->info(s->ctx, out);
}

static inline al_status al_source_read(const al_source *s, int16_t *buf, uint32_t *n)
{
    if (!s || !s->vt || !s->vt->read || !buf || !n)
        return AL_ERR_PARAM;
    if (s->vt->cancelled && s->vt->cancelled(s->ctx))
        return AL_ERR_CANCELLED;
    return s->vt->read(s->ctx, buf, n);
}

/* Memory-backed sequential source (tests / fixtures already decoded). */
typedef struct al_mem_source {
    const int16_t *interleaved;
    uint32_t frames;
    uint32_t pos;
    uint32_t sample_rate;
    uint16_t channels;
    volatile int cancel;
} al_mem_source;

void al_mem_source_init(al_mem_source *m, const int16_t *pcm, uint32_t frames,
                        uint32_t rate, uint16_t channels);
void al_mem_source_as_source(al_mem_source *m, al_source *out);
void al_mem_source_cancel(al_mem_source *m);

/* ---- configuration --------------------------------------------------------- */
typedef struct al_config {
    al_mode mode;
    al_pitch_algo pitch_algo;
    float a4_hz;              /* default 440 */
    float min_hz;             /* default ~32.7 (C1) for bass priority */
    float max_hz;             /* default 1000 */
    uint32_t window;          /* analysis window frames; 0 = auto */
    uint32_t hop;             /* hop frames; 0 = auto */
    float pitch_conf_min;     /* 0..1 */
    float onset_sensitivity;  /* 0..1; higher → more onsets */
    float silence_db;         /* relative to full-scale; e.g. -50 */
    float min_note_ms;        /* minimum note duration */
    float min_onset_ms;       /* minimum onset separation */
    float pitch_smooth;       /* 0..1 EMA; 0 = off */
    int dc_block;             /* 1 = high-pass DC removal */
    int downmix;              /* 1 = stereo → mono average (document phase cancel) */
    int channel_select;       /* -1 = downmix/mono policy; 0/1 = pick channel */
    uint8_t rhythm_note;      /* MIDI note for rhythm mode */
    uint8_t default_velocity; /* floor when energy tiny */
    uint32_t max_notes;       /* hard cap ≤ AL_NOTES_MAX */
    uint32_t max_input_frames;/* 0 = unlimited within source */
} al_config;

void al_config_defaults(al_config *c);

/* ---- analysis note (preserves source timing) ------------------------------- */
typedef struct al_note {
    uint32_t onset_frame;
    uint32_t duration_frames;
    uint8_t midi;
    uint8_t velocity;
    uint16_t warnings;
    float freq_hz;
    float cents; /* deviation from equal temperament at midi */
    float pitch_conf;
    float onset_conf;
} al_note;

typedef struct al_result {
    al_note *notes;
    uint32_t capacity;
    uint32_t count;
    uint32_t frames_processed;
    uint32_t sample_rate;
    uint32_t peak_scratch_bytes; /* reported by engine */
    uint32_t warnings_or;        /* union of note warnings + global */
} al_result;

void al_result_init(al_result *r, al_note *storage, uint32_t capacity);

/* ---- scratch (caller-owned; sized by al_scratch_bytes) --------------------- */
typedef struct al_scratch {
    float *window;     /* AL_WINDOW_MAX */
    float *yin;        /* AL_WINDOW_MAX */
    float *energy_ring;/* small history */
    int16_t *read_buf; /* interleaved read */
    uint32_t window_cap;
    uint32_t yin_cap;
    uint32_t energy_cap;
    uint32_t read_cap;
} al_scratch;

size_t al_scratch_bytes(void);
al_status al_scratch_bind(al_scratch *s, void *mem, size_t bytes);

/* ---- core analyze ---------------------------------------------------------- */
al_status al_analyze(const al_source *src, const al_config *cfg, al_scratch *scratch,
                     al_result *out);

/* Single-window pitch probes (for algorithm comparison / unit tests). */
al_status al_pitch_yin(const float *x, uint32_t n, float rate, float min_hz, float max_hz,
                       float *freq_out, float *conf_out, float *work /* ≥ n */);
al_status al_pitch_nacf(const float *x, uint32_t n, float rate, float min_hz, float max_hz,
                        float *freq_out, float *conf_out, float *work /* ≥ n */);

/* ---- Genesis mapping (host-only semantics; no firmware) -------------------- */
typedef struct al_map_config {
    uint32_t steps;          /* 16, 32, or 64 */
    uint32_t ticks_per_step; /* typically 480 */
    float dest_bpm;
    float source_bpm;        /* used as hint; 0 = derive from preserve elapsed */
    al_time_map time_mode;
    int quantize;            /* 1 = snap onset to step grid (required for native Apply) */
    uint8_t channel;         /* stored in gen_event for host SMF; not native-persisted */
    uint32_t subdivision;    /* steps per beat; default 1 */
} al_map_config;

void al_map_config_defaults(al_map_config *m);

/* Map into caller gen_event buffer without including genesis.h here.
 * Layout matches genesis gen_event: tick u32, note u8, vel u8, ch u8, pad u8, dur u32. */
typedef struct al_gen_event {
    uint32_t tick;
    uint8_t note;
    uint8_t velocity;
    uint8_t channel;
    uint8_t _pad;
    uint32_t duration;
} al_gen_event;

typedef struct al_map_result {
    al_gen_event *events;
    uint32_t capacity;
    uint32_t count;
    uint32_t truncated;  /* notes dropped past pattern / capacity */
    uint32_t collisions; /* same-step overwrites */
    uint32_t warnings;
} al_map_result;

void al_map_result_init(al_map_result *r, al_gen_event *storage, uint32_t capacity);

al_status al_map_to_genesis(const al_result *notes, uint32_t sample_rate,
                            const al_map_config *cfg, al_map_result *out);

#ifdef __cplusplus
}
#endif
#endif /* AUDIO_LAB_H */
