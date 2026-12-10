/* A2A experimental native-compatible sequential sources.
 * Does NOT call firmware. Does NOT link into production CFW.
 * Layout mirrors cfw `struct sample` / pool entry fields (see NATIVE_SAMPLE_POOL_MAP.md). */
#ifndef AL_NATIVE_SOURCE_H
#define AL_NATIVE_SOURCE_H

#include "audio_lab.h"
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/* Mirrors cfw/src/slice.h struct sample — host experimental view only. */
typedef struct al_sample_view {
    const int16_t *ch[2];
    uint32_t channels;
    uint32_t frames;
    float rate;
    const char *name;
    uint32_t start_frame; /* inclusive analysis window */
    uint32_t end_frame;   /* exclusive; 0 => frames */
} al_sample_view;

typedef struct al_sample_source {
    al_sample_view view;
    uint32_t pos; /* frames into [start,end) */
    volatile int cancel;
    uint32_t generation;     /* caller bumps on pool replace */
    uint32_t expect_generation;
} al_sample_source;

al_status al_sample_view_validate(const al_sample_view *v);
void al_sample_source_init(al_sample_source *s, const al_sample_view *v);
void al_sample_source_as_source(al_sample_source *s, al_source *out);
void al_sample_source_cancel(al_sample_source *s);
void al_sample_source_set_generation(al_sample_source *s, uint32_t gen);

/* Host-side pool entry parser matching Play+ 1.3.0 offsets (target.h).
 * Operates on a caller-built memory image of one pool entry + channel vectors.
 * This is layout-compatibility testing — NOT a live firmware memory read. */
#define AL_POOL_ENTRY_SIZE 0x38u
#define AL_ENT_CH_BEGIN 0x00u
#define AL_ENT_CH_END 0x04u
#define AL_ENT_FRAMES 0x0cu
#define AL_ENT_RATE 0x10u
#define AL_ENT_NAME 0x14u

typedef struct al_pool_entry_image {
    uint8_t raw[AL_POOL_ENTRY_SIZE];
    /* Channel pointer table the vector [begin,end) refers into (host pointers). */
    const int16_t *chan_ptrs[2];
    uint32_t nchan;
} al_pool_entry_image;

al_status al_pool_entry_build(al_pool_entry_image *img, const int16_t *ch0, const int16_t *ch1,
                              uint32_t channels, uint32_t frames, float rate, const char *name);
al_status al_pool_entry_parse(const al_pool_entry_image *img, al_sample_view *out);

/* Route C research: forward-only WAV open/read using only sequential reads
 * (no fseek). Host FILE* still used; claims no native SD seek. */
typedef struct al_wav_fwd {
    void *fp; /* FILE* */
    al_source_info info;
    uint32_t data_bytes_remaining;
    uint32_t frames_remaining;
    int eof;
    volatile int cancel;
    int owns_fp;
} al_wav_fwd;

al_status al_wav_fwd_open(al_wav_fwd *w, const char *path);
void al_wav_fwd_close(al_wav_fwd *w);
void al_wav_fwd_as_source(al_wav_fwd *w, al_source *out);
void al_wav_fwd_cancel(al_wav_fwd *w);

#ifdef __cplusplus
}
#endif
#endif
