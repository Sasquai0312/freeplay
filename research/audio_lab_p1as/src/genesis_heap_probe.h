/* P1A-S: allocation-free, bounded, fail-closed heap probe (numeric capture).
 * No extension .bss. No string formatting in firmware (host may format). */
#ifndef GENESIS_HEAP_PROBE_H
#define GENESIS_HEAP_PROBE_H

#include "cfw.h"

#define GHP_MAGIC 0x47485031u /* "GHP1" */
#define GHP_WALK_MAX 1024u
#define GHP_NEED 1264u

enum {
    GHP_OK = 0,
    GHP_ERR_META = 1,
    GHP_ERR_LIMIT = 2,
    GHP_ERR_UNSTABLE = 3,
    GHP_ERR_CYCLE = 4
};

typedef struct genesis_heap_probe {
    u32 magic;
    u32 count;
    u32 total;
    u32 largest;
    u32 sbrk_end;
    u32 headroom;
    u32 fits_need;
    u32 status;
} genesis_heap_probe;

void genesis_heap_probe_run(genesis_heap_probe *out);

#endif
