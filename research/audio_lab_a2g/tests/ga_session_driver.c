/* Thumb-2 driver for tests/ga_session_unicorn.py (A2G): runs the A2G Genesis Audio session
 * (cfw/src/genesis_audio.c of the A2G candidate worktree, unchanged) with stubbed firmware entries.
 * The "pool" is a table of struct sample in emulator RAM; fw_malloc_r hands out one static test
 * block, counts calls and records the reent pointer it was given. Never part of a firmware image. */
#include "genesis_audio.h"
#include "slice.h"

struct drv_env {
    struct sample pool[8];
    u32 pool_ok[8];
    u32 new_calls, new_size;
    void *new_block;
    void *slot;
    void *new_reent;
};

extern struct drv_env drv_env_obj; /* fixed emulator address (linker symbol) */

int cfw_sample_get(void *ctx, u32 idx, struct sample *out)
{
    struct drv_env *e = ctx;
    if (idx >= 8 || !e->pool_ok[idx])
        return 0;
    *out = e->pool[idx];
    return 1;
}

void *fw_malloc_r(void *reent, u32 size)
{
    drv_env_obj.new_calls++;
    drv_env_obj.new_size = size;
    drv_env_obj.new_reent = reent;
    return drv_env_obj.new_block;
}

u32 drv_sizeof(void)
{
    return sizeof(struct genesis_audio);
}

u32 drv_get(void)
{
    return (u32)genesis_audio_get(&drv_env_obj.slot);
}

int drv_fits(u32 n)
{
    return genesis_heap_fits(n);
}

int drv_begin(struct genesis_audio *a, u32 src, u32 steps, float bpm, float sens)
{
    return genesis_audio_begin(a, &drv_env_obj, src, steps, bpm, sens);
}

int drv_step(struct genesis_audio *a, u32 max_chunks)
{
    return genesis_audio_step(a, &drv_env_obj, max_chunks);
}

void drv_cancel(struct genesis_audio *a)
{
    genesis_audio_cancel(a);
}
