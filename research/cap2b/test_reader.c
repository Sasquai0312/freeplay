#include "reader.h"

#include <stdio.h>

static int fails;

static void expect(int cond, const char *name)
{
    printf("%s %s\n", cond ? "PASS" : "FAIL", name);
    if (!cond)
        fails++;
}

int main(void)
{
    int16_t pcm[8] = {1, 2, 3, 4, 5, 6, 7, 8};
    int16_t other[2] = {9, 9};
    struct rd_native n = {0};
    struct rd_adapter a;
    int16_t sample = 0;

    rd_note_on(&n, pcm, 0);
    expect(rd_native_read(&n, &sample) == RD_OK && sample == 1, "native_forward_read");
    rd_stop(&n);
    expect(n.active && n.data == pcm, "stop_does_not_retire");
    expect(rd_native_read(&n, &sample) == RD_OK, "read_continues_after_stop");

    rd_complete(&n);
    expect(!n.active && n.data == pcm, "completion_retains_pointer");
    expect(rd_native_read(&n, &sample) == RD_E_STATE, "inactive_native_does_not_read");
    expect(rd_audition(&n, pcm) == RD_OK && n.active, "audition_reuses_retained_pointer");
    expect(rd_audition(&n, other) == RD_E_STATE, "audition_requires_same_pointer");

    rd_note_on(&n, pcm + 4, 1);
    expect(rd_native_read(&n, &sample) == RD_OK && sample == 5, "native_reverse_read");

    rd_adapter_bind(&a, pcm, 7);
    expect(rd_adapter_begin_read(&a, 7) == RD_OK, "adapter_read_begins");
    rd_stop(&a.native);
    expect(rd_adapter_retire(&a, 7) == RD_OK, "explicit_retire");
    expect(rd_adapter_begin_read(&a, 7) == RD_E_RETIRED, "retired_blocks_new_read");
    expect(rd_adapter_ack(&a, 7) == RD_E_BUSY, "ack_waits_for_outstanding");
    expect(rd_adapter_end_read(&a, 7) == RD_OK, "outstanding_read_finishes");
    expect(rd_adapter_ack(&a, 7) == RD_OK && a.acked && a.native.data == 0, "ack_after_drain");
    expect(rd_adapter_begin_read(&a, 7) == RD_E_RETIRED, "acked_generation_stays_closed");
    expect(rd_adapter_begin_read(&a, 8) == RD_E_RETIRED, "stale_generation_refused");

    printf("RESULT reader fails=%d\n", fails);
    return fails ? 1 : 0;
}
