/* L2 retention: rhythm + acquisition reader. */
#include "a2d_freestanding.h"
#include "al_rhythm_min.h"

/* decls from a2d_acq_min.c */
typedef struct a2d_sample_view {
    const int16_t *ch0;
    const int16_t *ch1;
    uint32_t channels;
    uint32_t frames;
    uint32_t rate;
    uint32_t start;
    uint32_t end;
} a2d_sample_view;
typedef struct a2d_reader {
    a2d_sample_view view;
    uint32_t pos;
    uint32_t generation;
    uint32_t expect_generation;
    volatile int cancel;
} a2d_reader;
int a2d_reader_init(a2d_reader *r, const a2d_sample_view *v);
int a2d_reader_read(a2d_reader *r, int16_t *interleaved, uint32_t *nframes);
uint32_t a2d_map_q15_frame(uint32_t q15, uint32_t frames);

uint32_t a2d_rhythm_probe(void)
{
    static const int16_t silence[64];
    a2d_sample_view v;
    a2d_reader r;
    alr_config cfg;
    alr_state st;
    alr_event ev[4];
    int16_t buf[32];
    uint32_t n = 16, got = 0, map;
    a2d_memset(&v, 0, sizeof(v));
    v.ch0 = silence;
    v.channels = 1;
    v.frames = 64;
    v.rate = 44100;
    if (a2d_reader_init(&r, &v) != 0)
        return 0;
    map = a2d_map_q15_frame(0x4000, 64);
    alr_config_defaults(&cfg, 44100, 1);
    if (alr_init(&st, &cfg) != ALR_OK)
        return 0;
    if (a2d_reader_read(&r, buf, &n) != 0)
        return 0;
    if (alr_process(&st, buf, n, ev, 4, &got) != ALR_OK)
        return 0;
    return (uint32_t)alr_state_bytes() + got + map;
}
