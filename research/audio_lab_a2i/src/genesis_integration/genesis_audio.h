/* Genesis Audio lab: onset analysis of one pool sample, run in bounded slices from the main loop.
 * The PCM is only read. Results are per-step velocities that genesis_ui.c turns into gen_events
 * for the existing preview / Apply path. */
#ifndef GENESIS_AUDIO_H
#define GENESIS_AUDIO_H

#include "cfw.h"
#include "al_rhythm_min.h"

#define GA_MAGIC 0x47414131u /* "GAA1" */
#ifndef GA_CHUNK
#define GA_CHUNK 256u /* frames per engine call */
#endif
#define GA_STEPS 64u
#define GA_EV 4u             /* engine events per call: min onset 20 ms > 256 frames at >= 12.8 kHz */

enum { GA_IDLE = 0, GA_RUN, GA_DONE, GA_ERR_READ, GA_ERR_CHANGED, GA_ERR_ENGINE, GA_CANCELLED };

struct genesis_audio {
    u32 magic;
    const s16 *ch0, *ch1; /* bound view of the pool entry; compared on every slice */
    u32 channels, frames, pos, limit;
    float step_frames;
    u8 src, phase, steps, pad;
    u8 vel[GA_STEPS]; /* 0 = no onset quantised to that step */
    alr_state st;
    alr_event ev[GA_EV];
    s16 buf[GA_CHUNK * 2];
};

/* Read-only free-list scan: 1 only when the list is well formed and a free chunk already fits n. */
int genesis_heap_fits(u32 n);
/* Allocate once into *slot after genesis_heap_fits with the nonfatal _malloc_r; returns the existing
 * object when present, 0 when refused or when the allocator returns NULL. */
struct genesis_audio *genesis_audio_get(void **slot);
int genesis_audio_begin(struct genesis_audio *a, void *ctx, u32 src, u32 steps, float bpm, float sens);
/* Runs up to max_chunks engine calls; returns the phase. */
int genesis_audio_step(struct genesis_audio *a, void *ctx, u32 max_chunks);
void genesis_audio_cancel(struct genesis_audio *a);
/* 1 when the pool entry still matches the identity captured at begin. */
int genesis_audio_source_matches(const struct genesis_audio *a, void *ctx);

#endif
