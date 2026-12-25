/* Isolated coordinated sample-pool reservation model for Play+ 1.3.0 / FreePlay 1.0.1.
 * Discovery follows hooks.c: the arena sits at the pool end, or immediately above a
 * patch-heap header whose first word is the byte distance from that end to the arena.
 * A bare POOL_CAP reduction leaves the arena header behind and is rejected.
 */
#ifndef CAP2B_RESERVE_H
#define CAP2B_RESERVE_H

#include <stdint.h>

#define RSV_ARENA 0x10000u
#define RSV_STREAM 0x130000u
#define RSV_USB_RING_BYTES (65536u * 4u)
#define RSV_ARENA_MAGIC 0x41524e41u
#define RSV_PH_MAGIC 0x50484541u
#define RSV_ALIGN 32u

enum rsv_err {
    RSV_OK = 0,
    RSV_E_REFUSE = 1,
    RSV_E_STATE = 2,
    RSV_E_LAYOUT = 3
};

struct rsv_pool {
    uint8_t *mem;
    uint32_t mem_bytes;
    uint32_t data;
    uint32_t cap;
    uint32_t used;
    uint32_t arena_base;
    uint32_t init_patch;
    uint32_t patch_bytes;
    uint8_t usb_armed;
    uint8_t held;
    uint32_t saved_cap;
    uint32_t capture_at;
    uint32_t capture_bytes;
    uint32_t link_at;
};

void rsv_init(struct rsv_pool *p, uint8_t *mem, uint32_t mem_bytes, uint32_t used_bytes,
              uint32_t patch_bytes, int usb_armed);
int rsv_discover(const struct rsv_pool *p);
int rsv_admit(struct rsv_pool *p, uint32_t capture_bytes);
int rsv_release(struct rsv_pool *p);
int rsv_bare_cap_decrement(struct rsv_pool *p, uint32_t capture_bytes);
uint32_t rsv_sample_checksum(const struct rsv_pool *p, uint32_t nbytes);

#endif
