#include "session.h"

#include <stdio.h>
#include <stdlib.h>

int main(void)
{
    uint32_t bytes = cap1_bytes_needed(120000u, CAP1_GUARD_FRAMES);
    void *mem = malloc(bytes);
    struct cap1 e;
    uint32_t digest = 0;
    int rc;
    if (!mem)
        return 2;
    rc = cap2b_session(&e, mem, bytes, &digest);
    printf("host_rc=%d digest=%08x loops=%u keeps=%u frames=%u sizeof_cap1=%u\n",
           rc, digest, e.loops, e.keeps,
           e.have_kept ? cap1_buffer(&e, e.kept_idx)->frames : 0u,
           (unsigned)sizeof(struct cap1));
    free(mem);
    return rc ? 1 : 0;
}
