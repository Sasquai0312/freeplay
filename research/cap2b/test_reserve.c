#include "reserve.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int fails;

static void expect(int cond, const char *name)
{
    printf("%s %s\n", cond ? "PASS" : "FAIL", name);
    if (!cond)
        fails++;
}

int main(void)
{
    /* 12 MiB model pool: enough for samples, capture, USB ring and protected top. */
    uint32_t bytes = 12u * 1024u * 1024u;
    uint8_t *mem = (uint8_t *)malloc(bytes);
    struct rsv_pool p;
    uint32_t sum;
    uint32_t capture = 4233600u + 3u * 2u * 2u * 256u * 2u; /* payload plus 256-frame guards */

    expect(mem != 0, "reserve_memory");
    rsv_init(&p, mem, bytes, 256u * 1024u, 0, 0);
    expect(rsv_discover(&p) == RSV_OK, "discover_fresh_arena");
    sum = rsv_sample_checksum(&p, 256u * 1024u);

    expect(rsv_bare_cap_decrement(&p, capture) == RSV_E_LAYOUT, "bare_cap_decrement_breaks_arena");
    p.cap = p.saved_cap;
    expect(rsv_discover(&p) == RSV_OK, "bare_decrement_restored_for_next_case");

    expect(rsv_admit(&p, capture) == RSV_OK, "admit_capture");
    expect(p.held && rsv_discover(&p) == RSV_OK, "admit_keeps_discoverable_arena");
    expect(rsv_sample_checksum(&p, 256u * 1024u) == sum, "admit_leaves_samples");
    expect(p.capture_at >= p.used, "capture_above_used");
    expect(rsv_release(&p) == RSV_OK && !p.held, "release_capture");
    expect(rsv_sample_checksum(&p, 256u * 1024u) == sum, "release_leaves_samples");
    expect(p.cap == p.saved_cap, "release_restores_cap");

    rsv_init(&p, mem, bytes, 256u * 1024u, 4096u, 1);
    expect(rsv_discover(&p) == RSV_OK, "discover_patch_and_usb");
    sum = rsv_sample_checksum(&p, 256u * 1024u);
    expect(rsv_admit(&p, capture) == RSV_E_REFUSE, "refuse_while_usb_ring_armed");
    expect(rsv_sample_checksum(&p, 256u * 1024u) == sum, "usb_refusal_leaves_samples");
    p.usb_armed = 0;
    expect(rsv_admit(&p, capture) == RSV_OK, "admit_with_patch_heap");
    expect(rsv_sample_checksum(&p, 256u * 1024u) == sum, "patch_admit_leaves_samples");
    expect(rsv_release(&p) == RSV_OK, "rollback_after_admit");
    expect(rsv_discover(&p) == RSV_OK, "rollback_discovers");

    /* Refusal: pool almost full. */
    rsv_init(&p, mem, bytes, bytes - RSV_ARENA - RSV_STREAM - 1024u, 0, 0);
    sum = rsv_sample_checksum(&p, 4096u);
    expect(rsv_admit(&p, capture) == RSV_E_REFUSE && !p.held, "refuse_when_full");
    expect(rsv_sample_checksum(&p, 4096u) == sum, "refuse_leaves_samples");
    expect(rsv_discover(&p) == RSV_OK, "refuse_leaves_layout");

    free(mem);
    printf("RESULT reserve fails=%d\n", fails);
    return fails ? 1 : 0;
}
