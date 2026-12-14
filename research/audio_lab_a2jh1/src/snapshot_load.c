/* GAR1 checker and the one-shot native read. Not a production reader. */
#if defined(A2JH1_HOST)
#include <stddef.h>
#include <stdint.h>
typedef uint8_t u8;
typedef uint16_t u16;
typedef uint32_t u32;
#else
#include "cfw.h"
#include "slice.h"
#endif

#define RHYTHM_MAGIC 0x31524147u
#define RHYTHM_BYTES 80u
#define GAR_PATH "/AudioLab/source.gar"

static u32 rd32(const u8 *p)
{
    return (u32)p[0] | ((u32)p[1] << 8) | ((u32)p[2] << 16) | ((u32)p[3] << 24);
}

static u16 rd16(const u8 *p)
{
    return (u16)((u16)p[0] | ((u16)p[1] << 8));
}

static u32 fnv1a(const u8 *p, u32 n)
{
    u32 h = 2166136261u;
    u32 i;
    for (i = 0; i < n; i++) {
        h ^= p[i];
        h *= 16777619u;
    }
    return h;
}

int a2jh1_check_rhythm(const u8 *rec, u32 n, u8 *vel, u16 *bpm_x10, u8 *steps, u8 *sens)
{
    u16 nsteps, bpm;
    u32 i;
    if (!rec || n != RHYTHM_BYTES || !vel || !bpm_x10 || !steps || !sens)
        return 0;
    if (rd32(rec) != RHYTHM_MAGIC || rd16(rec + 4) != 1)
        return 0;
    nsteps = rd16(rec + 6);
    if (nsteps < 1 || nsteps > 64 || rec[8] > 100 || rec[9] != 0)
        return 0;
    bpm = rd16(rec + 10);
    if (bpm < 200 || bpm > 4000)
        return 0;
    for (i = 0; i < 64; i++) {
        if (rec[12 + i] > 127)
            return 0;
        if (i >= nsteps && rec[12 + i] != 0)
            return 0;
    }
    if (fnv1a(rec, 76) != rd32(rec + 76))
        return 0;
    for (i = 0; i < 64; i++)
        vel[i] = rec[12 + i];
    *bpm_x10 = bpm;
    *steps = (u8)nsteps;
    *sens = rec[8];
    return 1;
}

#ifndef A2JH1_HOST

extern int fw_file_open(void *file, const char *path, u32 mode);
extern int fw_file_read(void *file, void *dst, u32 n);
extern int fw_file_close(void *file);
extern int genesis_heap_fits(u32 n);

/* Payload bytes fw_file_open passes to operator new. The heap inspection
 * adds the allocator's own alignment and header. */
#define FIL_PAYLOAD 0x250u

int a2jh1_read_rhythm(u8 *vel, u16 *bpm_x10, u8 *steps, u8 *sens)
{
    u8 fil[0x70] __attribute__((aligned(4)));
    u8 rec[RHYTHM_BYTES];
    u8 extra = 0;
    int n, n2, closed, i;
    for (i = 0; i < (int)sizeof fil; i++)
        fil[i] = 0;
    if (!genesis_heap_fits(FIL_PAYLOAD))
        return 0;
    if (!fw_file_open(fil, GAR_PATH, 0x01u))
        return 0;
    n = fw_file_read(fil, rec, RHYTHM_BYTES);
    if (n != (int)RHYTHM_BYTES) {
        fw_file_close(fil);
        return 0;
    }
    n2 = fw_file_read(fil, &extra, 1);
    if (n2 != 0) {
        fw_file_close(fil);
        return 0;
    }
    closed = fw_file_close(fil);
    if (closed != 1)
        return 0;
    return a2jh1_check_rhythm(rec, RHYTHM_BYTES, vel, bpm_x10, steps, sens);
}

#endif
