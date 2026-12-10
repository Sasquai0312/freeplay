#include "al_pitch_min.h"
#include "al_rhythm_min.h"
#include <stdio.h>

int main(void)
{
    printf("alr_state_bytes=%zu\n", alr_state_bytes());
    printf("sizeof(alr_state)=%zu\n", sizeof(alr_state));
    printf("sizeof(alr_event)=%zu\n", sizeof(alr_event));
    printf("alp_state_bytes=%zu\n", alp_state_bytes());
    printf("sizeof(alp_state)=%zu\n", sizeof(alp_state));
    printf("sizeof(alp_note)=%zu\n", sizeof(alp_note));
    printf("ALP_RING_MAX=%d\n", ALP_RING_MAX);
    return 0;
}
