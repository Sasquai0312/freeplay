/* Thumb-2 driver for tests/a2g_heap_check_unicorn.py. Links genesis_audio.c (A2F or A2G variant)
 * against the real stock newlib-nano allocator code, which the test maps from the stock image at its
 * own addresses. Only cfw_sample_get is stubbed. Never part of a firmware image. */
#include "genesis_audio.h"
#include "slice.h"

extern void *drv_slot_obj; /* fixed emulator address (linker symbol) */

int cfw_sample_get(void *ctx, u32 idx, struct sample *out)
{
    (void)ctx;
    (void)idx;
    (void)out;
    return 0;
}

int drv_fits(u32 n)
{
    return genesis_heap_fits(n);
}

u32 drv_get(void)
{
    return (u32)genesis_audio_get(&drv_slot_obj);
}

u32 drv_sizeof(void)
{
    return sizeof(struct genesis_audio);
}
