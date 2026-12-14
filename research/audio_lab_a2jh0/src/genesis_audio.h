/* A2J-H0 measurement session. Analysis state and the streaming buffer are omitted.
 * The fields that remain are the ones the existing preview path reads after analysis.
 * This header is copied into disposable worktrees. It is not the production session. */
#ifndef GENESIS_AUDIO_H
#define GENESIS_AUDIO_H

#include "cfw.h"

#define GA_MAGIC 0x47414131u /* "GAA1" */
#define GA_STEPS 64u

enum { GA_IDLE = 0, GA_RUN, GA_DONE, GA_ERR_READ, GA_ERR_CHANGED, GA_ERR_ENGINE, GA_CANCELLED };

struct genesis_audio {
    u32 magic;
    u32 pos;
    u32 limit;
    float step_frames;
    u8 src, phase, steps, pad;
    u8 vel[GA_STEPS];
};

int genesis_heap_fits(u32 n);
struct genesis_audio *genesis_audio_get(void **slot);
int genesis_audio_begin(struct genesis_audio *a, void *ctx, u32 src, u32 steps, float bpm, float sens);
int genesis_audio_step(struct genesis_audio *a, void *ctx, u32 max_chunks);
void genesis_audio_cancel(struct genesis_audio *a);
int genesis_audio_source_matches(const struct genesis_audio *a, void *ctx);

#endif
