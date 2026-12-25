#include "reserve.h"

static uint32_t align_up(uint32_t n, uint32_t a)
{
    return (n + a - 1u) & ~(a - 1u);
}

static void put32(uint8_t *m, uint32_t at, uint32_t v)
{
    m[at] = (uint8_t)v;
    m[at + 1] = (uint8_t)(v >> 8);
    m[at + 2] = (uint8_t)(v >> 16);
    m[at + 3] = (uint8_t)(v >> 24);
}

static uint32_t get32(const uint8_t *m, uint32_t at)
{
    return (uint32_t)m[at] | ((uint32_t)m[at + 1] << 8) | ((uint32_t)m[at + 2] << 16) |
           ((uint32_t)m[at + 3] << 24);
}

static uint32_t pool_end(const struct rsv_pool *p)
{
    return p->data + p->cap * 2u;
}

static void write_arena(struct rsv_pool *p)
{
    uint32_t base = p->arena_base;
    uint32_t top = p->mem_bytes;
    put32(p->mem, base + 0, 16);
    put32(p->mem, base + 4, RSV_ARENA_MAGIC);
    put32(p->mem, base + 8, p->data);
    put32(p->mem, base + 12, top - base - RSV_ARENA);
}

static void write_link(struct rsv_pool *p, uint32_t end, uint32_t span)
{
    put32(p->mem, end + 0, span);
    put32(p->mem, end + 4, RSV_PH_MAGIC);
    put32(p->mem, end + 8, p->data);
}

void rsv_init(struct rsv_pool *p, uint8_t *mem, uint32_t mem_bytes, uint32_t used_bytes,
              uint32_t patch_bytes, int usb_armed)
{
    uint32_t top = mem_bytes;
    uint32_t cap_end;
    for (uint32_t i = 0; i < mem_bytes; i++)
        mem[i] = 0;
    p->mem = mem;
    p->mem_bytes = mem_bytes;
    p->data = 0;
    p->arena_base = (top - RSV_ARENA - RSV_STREAM) & ~(RSV_ALIGN - 1u);
    p->init_patch = patch_bytes ? align_up(patch_bytes, 8) : 0;
    p->patch_bytes = p->init_patch;
    p->usb_armed = usb_armed ? 1 : 0;
    p->held = 0;
    p->capture_at = 0;
    p->capture_bytes = 0;
    cap_end = p->arena_base - p->init_patch;
    p->cap = cap_end / 2u;
    p->used = used_bytes;
    p->saved_cap = p->cap;
    write_arena(p);
    if (p->init_patch)
        write_link(p, cap_end, p->init_patch);
    for (uint32_t i = 0; i < used_bytes && i < cap_end; i++)
        mem[i] = (uint8_t)(0x5Au ^ (i & 0xffu));
}

int rsv_discover(const struct rsv_pool *p)
{
    uint32_t end = pool_end(p);
    uint32_t arena;
    if (!p || (end & 7u) || end + 16u > p->mem_bytes)
        return RSV_E_LAYOUT;
    if (get32(p->mem, end + 4) == RSV_PH_MAGIC && get32(p->mem, end + 8) == p->data) {
        uint32_t span = get32(p->mem, end);
        if ((span & 7u) || span >= 0x01000000u)
            return RSV_E_LAYOUT;
        arena = end + span;
    } else {
        arena = end;
    }
    if (arena != p->arena_base)
        return RSV_E_LAYOUT;
    if (get32(p->mem, arena + 4) != RSV_ARENA_MAGIC || get32(p->mem, arena + 8) != p->data)
        return RSV_E_LAYOUT;
    if (get32(p->mem, arena + 12) < RSV_STREAM)
        return RSV_E_LAYOUT;
    return RSV_OK;
}

uint32_t rsv_sample_checksum(const struct rsv_pool *p, uint32_t nbytes)
{
    uint32_t h = 2166136261u;
    if (nbytes > p->used)
        nbytes = p->used;
    for (uint32_t i = 0; i < nbytes; i++) {
        h ^= p->mem[i];
        h *= 16777619u;
    }
    return h;
}

int rsv_admit(struct rsv_pool *p, uint32_t capture_bytes)
{
    uint32_t end;
    uint32_t usb;
    uint32_t new_end;
    uint32_t span;

    if (!p || p->held)
        return RSV_E_STATE;
    if (rsv_discover(p) != RSV_OK)
        return RSV_E_LAYOUT;
    /* Sample-from-USB places its ring on the current pool tail. Capture ARM and
     * an armed USB ring cannot share that tail without a further contract. */
    if (p->usb_armed)
        return RSV_E_REFUSE;

    capture_bytes = align_up(capture_bytes, RSV_ALIGN);
    usb = 0;
    end = pool_end(p);
    if (end < p->used + capture_bytes + usb)
        return RSV_E_REFUSE;
    /* 16-byte link header sits at the lowered end; PCM follows it. */
    if (end < capture_bytes + 32u)
        return RSV_E_REFUSE;
    new_end = (end - capture_bytes - 32u) & ~1u;
    if (new_end < p->used)
        return RSV_E_REFUSE;

    p->saved_cap = p->cap;
    p->link_at = new_end;
    p->capture_at = align_up(new_end + 16u, RSV_ALIGN);
    p->capture_bytes = capture_bytes;
    /* Link the lowered end to the unmoved arena. Stream and arena sizes stay put. */
    span = p->arena_base - new_end;
    write_link(p, new_end, span);
    p->patch_bytes = span;
    p->cap = new_end / 2u;
    p->held = 1;
    if (rsv_discover(p) != RSV_OK) {
        p->cap = p->saved_cap;
        p->held = 0;
        p->patch_bytes = p->init_patch;
        return RSV_E_LAYOUT;
    }
    if (p->capture_at + p->capture_bytes > p->arena_base)
        return RSV_E_LAYOUT;
    for (uint32_t i = 0; i < p->capture_bytes; i++)
        p->mem[p->capture_at + i] = 0;
    return RSV_OK;
}

int rsv_release(struct rsv_pool *p)
{
    uint32_t end;
    if (!p || !p->held)
        return RSV_E_STATE;
    p->cap = p->saved_cap;
    p->patch_bytes = p->init_patch;
    p->held = 0;
    p->capture_bytes = 0;
    end = pool_end(p);
    write_arena(p);
    if (p->init_patch)
        write_link(p, end, p->init_patch);
    else {
        for (uint32_t i = 0; i < 16u; i++)
            p->mem[p->link_at + i] = 0;
    }
    return rsv_discover(p);
}

int rsv_bare_cap_decrement(struct rsv_pool *p, uint32_t capture_bytes)
{
    uint32_t end;
    if (!p || rsv_discover(p) != RSV_OK)
        return RSV_E_LAYOUT;
    capture_bytes = align_up(capture_bytes, RSV_ALIGN);
    end = pool_end(p);
    if (end < p->used + capture_bytes)
        return RSV_E_REFUSE;
    p->saved_cap = p->cap;
    p->cap = ((end - capture_bytes) & ~1u) / 2u;
    return rsv_discover(p);
}
