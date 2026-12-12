/* P1A-R: allocation-free, bounded, fail-closed heap probe.
 * Instantaneous capacity is not a guarantee of a later allocation.
 * Double-walk agreement is a stability check, not proof of race freedom. */
#ifndef GENESIS_HEAP_PROBE_H
#define GENESIS_HEAP_PROBE_H

#include "cfw.h"

#define GHP_MAGIC 0x47485031u /* "GHP1" */
#define GHP_WALK_MAX 1024u
#define GHP_NEED 1264u /* Audio Lab allocator chunk size (request + header) */

enum {
    GHP_OK = 0,
    GHP_ERR_META = 1,      /* malformed list or arena */
    GHP_ERR_LIMIT = 2,     /* hit walk bound */
    GHP_ERR_UNSTABLE = 3,  /* two consecutive walks disagreed */
    GHP_ERR_CYCLE = 4      /* Floyd cycle detected */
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

void genesis_heap_probe_run(genesis_heap_probe *out);

/* Format one line into dst[0..cap-1], NUL-terminated. Returns bytes used
 * excluding NUL. Stack buffer only; no allocation. */
u32 genesis_heap_probe_format(const genesis_heap_probe *p, char *dst, u32 cap, u32 which);

#endif
