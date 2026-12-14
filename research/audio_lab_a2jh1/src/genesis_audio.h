/* A2J-H1 offline prototype session. The grid is the snapshot. No PCM pointers. */
#ifndef GENESIS_AUDIO_H
#define GENESIS_AUDIO_H

#include "cfw.h"

#define GA_MAGIC 0x47414131u /* "GAA1" */
#define GA_STEPS 64u
#define GA_TICKS 480u

enum { GA_IDLE = 0, GA_RUN, GA_DONE, GA_ERR_READ, GA_ERR_CHANGED, GA_ERR_ENGINE, GA_CANCELLED };

struct genesis_audio {
    u32 magic;
    u32 pos;
    u32 limit;
    u16 bpm_x10;
    u8 src;
    u8 phase;
    u8 steps;
    u8 pad;
    u8 vel[GA_STEPS];
};

int genesis_heap_fits(u32 n);
struct genesis_audio *genesis_audio_get(void **slot);
int genesis_audio_begin(struct genesis_audio *a, void *ctx, u32 src, u32 steps, float bpm, float sens);
/* Integer entry used by the UI wrapper and by the emulator. bpm_x10 is tempo in tenths.
 * sens_pct is 0..100. Returns GA_DONE only after a validated record is closed and stored. */
int genesis_audio_load(struct genesis_audio *a, u32 steps, u32 bpm_x10, u32 sens_pct);
int genesis_audio_step(struct genesis_audio *a, void *ctx, u32 max_chunks);
void genesis_audio_cancel(struct genesis_audio *a);
void genesis_audio_retire(struct genesis_audio *a);
int genesis_audio_source_matches(const struct genesis_audio *a, void *ctx);
int genesis_audio_tempo_ok(const struct genesis_audio *a, float bpm);
/* One preview event. packed is root | vmin<<8 | vmax<<16. Returns 0 when index is past the grid.
 * The low 8 bits of a nonzero result are the note, the next 8 the clamped velocity,
 * the next 8 the step, and bit 31 is set. Duration is the gate argument. */
u32 genesis_audio_event_word(const struct genesis_audio *a, u32 index, u32 packed, u32 gate);

#endif
