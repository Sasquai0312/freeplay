/* P1A: allocation-free, bounded, fail-closed heap probe (design from
 * research/audio_lab_a2h/P1_DIAGNOSTIC_SPECIFICATION.md).
 *
 * Does not call _malloc_r, operator new, malloc, free or sbrk. Does not write
 * heap metadata. Instantaneous capacity is not a guarantee of a later allocation. */
#ifndef GENESIS_HEAP_PROBE_H
#define GENESIS_HEAP_PROBE_H

#include "cfw.h"

#define GHP_MAGIC 0x47485031u /* "GHP1" */
#define GHP_WALK_MAX 1024u
#define GHP_NEED 1264u /* Audio Lab allocator chunk size (request + header) */

enum {
    GHP_OK = 0,
    GHP_ERR_META = 1, /* malformed list or arena */
    GHP_ERR_LIMIT = 2 /* hit walk bound */
};

typedef struct genesis_heap_probe {
    u32 magic;
    u32 count;     /* free chunks visited */
    u32 total;     /* sum of free chunk sizes */
    u32 largest;   /* largest free chunk size */
    u32 sbrk_end;  /* value at 0x2003b198 when well formed */
    u32 headroom;  /* heap_hi - sbrk_end when well formed */
    u32 fits_need; /* 1 if largest >= GHP_NEED */
    u32 status;    /* GHP_OK / GHP_ERR_* */
} genesis_heap_probe;

/* Walk the stock free list. Locals only; no heap mutation. */
void genesis_heap_probe_run(genesis_heap_probe *out);

/* Format one toast line into dst[0..cap-1], NUL-terminated. Returns bytes used
 * excluding NUL. Uses only the probe fields; no allocation. */
u32 genesis_heap_probe_format(const genesis_heap_probe *p, char *dst, u32 cap, u32 which);

#endif
