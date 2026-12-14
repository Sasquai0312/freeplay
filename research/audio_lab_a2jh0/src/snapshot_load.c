/* Research-only validators for a compact record. Not a production reader and not a format adoption.
 * The file calls sit behind a zero volatile guard, so a run of the measurement image returns first. */
#if defined(A2JH0_HOST)
#include <stddef.h>
#include <stdint.h>
typedef uint8_t u8;
typedef uint16_t u16;
typedef uint32_t u32;
#else
#include "cfw.h"
#endif

#define RHYTHM_MAGIC 0x31524147u /* "GAR1" little-endian bytes G A R 1 */
#define EVENTS_MAGIC 0x31454147u /* "GAE1" */
#define RHYTHM_BYTES 80u
#define EVENT_BYTES 8u
#define EVENT_MAX 64u
#define EVENTS_CAP (16u + EVENT_MAX * EVENT_BYTES + 4u)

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

int a2jh0_check_rhythm(const u8 *rec, u32 n, u8 *vel, u16 *bpm_x10, u8 *steps, u8 *sens)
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
    if (fnv1a(rec, 76) != rd32(rec + 76))
        return 0;
    for (i = 0; i < 64; i++)
        vel[i] = rec[12 + i];
    *bpm_x10 = bpm;
    *steps = (u8)nsteps;
    *sens = rec[8];
    return 1;
}

int a2jh0_check_events(const u8 *rec, u32 n, u8 *count_out)
{
    u16 ver, count, steps, bpm;
    u32 i, prev;
    u32 need;
    if (!rec || !count_out)
        return 0;
    if (n < 20 || rd32(rec) != EVENTS_MAGIC || rd16(rec + 4) != 1)
        return 0;
    ver = rd16(rec + 4);
    (void)ver;
    count = rd16(rec + 6);
    steps = rd16(rec + 8);
    bpm = rd16(rec + 10);
    if (count > EVENT_MAX || steps < 1 || steps > 64 || bpm < 200 || bpm > 4000)
        return 0;
    if (rec[12] > 100 || rec[13] != 0 || rd16(rec + 14) != 0)
        return 0;
    need = 16u + (u32)count * EVENT_BYTES + 4u;
    if (n != need || need > EVENTS_CAP)
        return 0;
    prev = 0;
    for (i = 0; i < count; i++) {
        const u8 *e = rec + 16 + i * EVENT_BYTES;
        u32 tick = rd32(e);
        u16 dur = rd16(e + 6);
        if (i && tick <= prev)
            return 0;
        if (e[4] > 127 || e[5] < 1 || e[5] > 127 || dur < 1 || dur > 960)
            return 0;
        prev = tick;
    }
    if (fnv1a(rec, need - 4u) != rd32(rec + need - 4u))
        return 0;
    *count_out = (u8)count;
    return 1;
}

#ifndef A2JH0_HOST
#include "a2jh0_mode.h"

extern int fw_file_open(void *file, const char *path, u32 mode);
extern int fw_file_read(void *file, void *dst, u32 n);
extern int fw_file_close(void *file);

static int closed(void)
{
    volatile u32 hold = 0;
    return hold == 0;
}

#if defined(A2JH0_RHYTHM)
int a2jh0_load_rhythm(u8 *vel, u16 *bpm_x10, u8 *steps, u8 *sens)
{
    u8 fil[0x70] __attribute__((aligned(4)));
    u8 rec[RHYTHM_BYTES];
    u8 extra = 0;
    int n, n2, i;
    if (closed())
        return 0;
    for (i = 0; i < (int)sizeof fil; i++)
        fil[i] = 0;
    if (!fw_file_open(fil, "/AudioLab/rhythm.bin", 0x01u))
        return 0;
    n = fw_file_read(fil, rec, RHYTHM_BYTES);
    n2 = fw_file_read(fil, &extra, 1);
    fw_file_close(fil);
    if (n != (int)RHYTHM_BYTES || n2 != 0)
        return 0;
    return a2jh0_check_rhythm(rec, RHYTHM_BYTES, vel, bpm_x10, steps, sens);
}
#endif

#if defined(A2JH0_EVENTS)
int a2jh0_load_events(u8 *marker)
{
    u8 fil[0x70] __attribute__((aligned(4)));
    u8 rec[EVENTS_CAP];
    u8 extra = 0;
    int n, n2, i;
    u8 count = 0;
    if (closed() || !marker)
        return 0;
    for (i = 0; i < (int)sizeof fil; i++)
        fil[i] = 0;
    if (!fw_file_open(fil, "/AudioLab/events.bin", 0x01u))
        return 0;
    n = fw_file_read(fil, rec, 20);
    if (n != 20) {
        fw_file_close(fil);
        return 0;
    }
    {
        u16 count16 = rd16(rec + 6);
        u32 need;
        if (count16 > EVENT_MAX) {
            fw_file_close(fil);
            return 0;
        }
        need = 16u + (u32)count16 * EVENT_BYTES + 4u;
        if (need < 20 || need > EVENTS_CAP) {
            fw_file_close(fil);
            return 0;
        }
        n2 = fw_file_read(fil, rec + 20, need - 20);
        if (n2 != (int)(need - 20)) {
            fw_file_close(fil);
            return 0;
        }
        n = fw_file_read(fil, &extra, 1);
        fw_file_close(fil);
        if (n != 0)
            return 0;
        if (!a2jh0_check_events(rec, need, &count))
            return 0;
    }
    *marker = count;
    return 1;
}
#endif

#endif
