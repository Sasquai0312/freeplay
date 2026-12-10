/* L1 retention root: ensure compact rhythm core survives section GC. */
#include "a2d_freestanding.h"
#include "al_rhythm_min.h"

/* Exported Thumb entry kept via gc_keep. Returns state bytes as a smoke side-effect. */
uint32_t a2d_rhythm_probe(void)
{
    alr_config cfg;
    alr_state st;
    alr_event ev;
    int16_t z[8];
    uint32_t n = 0;
    unsigned i;
    alr_config_defaults(&cfg, 44100, 1);
    if (alr_init(&st, &cfg) != ALR_OK)
        return 0;
    for (i = 0; i < 8; i++)
        z[i] = 0;
    if (alr_process(&st, z, 8, &ev, 1, &n) != ALR_OK)
        return 0;
    return (uint32_t)alr_state_bytes() + n;
}
