/* Non-production size model. Not an Audio Lab reader and not a specification.
 * Call sites live behind a volatile guard in genesis_audio.c. This file is
 * linked so the executable span includes the checks. It is not executed. */
#include "c3r2_mode.h"

typedef unsigned int u32;
typedef unsigned short u16;
typedef unsigned char u8;
typedef int s32;

extern int fw_file_open(void *f, const char *path, u32 mode);
extern s32 fw_file_read(void *f, void *buf, u32 n);
extern int fw_file_close(void *f);

#define FIL_BYTES 0x70u
#define FA_READ 0x01u
#define CHUNK 1024u
#define RIFF_MAX 0x01000000u
#define FRAME_CAP 10000000u
#define MAX_CHUNKS 32u

static const char SRC[] = "/AudioLab/source.wav";

static void zero_fil(u8 *fil)
{
    u32 i;
    for (i = 0; i < FIL_BYTES; i++)
        fil[i] = 0;
}

static void close_fil(u8 *fil)
{
    fw_file_close(fil);
    zero_fil(fil);
}

static int read_full(u8 *fil, void *dst, u32 n)
{
    u8 *p = dst;
    while (n) {
        u32 ask = n > CHUNK ? CHUNK : n;
        s32 g = fw_file_read(fil, p, ask);
        if (g <= 0 || (u32)g > ask)
            return 0;
        p += (u32)g;
        n -= (u32)g;
    }
    return 1;
}

#if C3R2_FMT != 3
static int skip_bytes(u8 *fil, u8 *scratch, u32 scratch_n, u32 n)
{
    if (!scratch_n)
        return 0;
    while (n) {
        u32 k = n > scratch_n ? scratch_n : n;
        if (k > CHUNK)
            k = CHUNK;
        if (!read_full(fil, scratch, k))
            return 0;
        n -= k;
    }
    return 1;
}
#endif

static u32 rd32(const u8 *p)
{
    return (u32)p[0] | (u32)p[1] << 8 | (u32)p[2] << 16 | (u32)p[3] << 24;
}

static int pcm16_fields(const u8 *fmt, u32 *rate, u16 *channels)
{
    u16 tag = (u16)fmt[0] | (u16)fmt[1] << 8;
    u16 ch = (u16)fmt[2] | (u16)fmt[3] << 8;
    u32 sr = rd32(fmt + 4);
    u32 byte_rate = rd32(fmt + 8);
    u16 align = (u16)fmt[12] | (u16)fmt[13] << 8;
    u16 bits = (u16)fmt[14] | (u16)fmt[15] << 8;
    u32 block;
    if (tag != 1 || (ch != 1 && ch != 2) || bits != 16)
        return 0;
    if (sr < 8000u || sr > 96000u)
        return 0;
    block = (u32)ch * 2u;
    if (align != block)
        return 0;
    if (sr > 0xffffffffu / block || byte_rate != sr * block)
        return 0;
    *rate = sr;
    *channels = ch;
    return 1;
}

static int data_bytes_ok(u32 nbytes, u16 channels)
{
    u32 block = (u32)channels * 2u;
    if (!channels || !block || nbytes < block || (nbytes % block))
        return 0;
    if (nbytes / block > FRAME_CAP)
        return 0;
    return 1;
}

static int riff_ok(const u8 *hdr, u32 *remain)
{
    u32 sz;
    if (hdr[0] != 'R' || hdr[1] != 'I' || hdr[2] != 'F' || hdr[3] != 'F')
        return 0;
    if (hdr[8] != 'W' || hdr[9] != 'A' || hdr[10] != 'V' || hdr[11] != 'E')
        return 0;
    sz = rd32(hdr + 4);
    if (sz < 4u || sz > RIFF_MAX)
        return 0;
    *remain = sz - 4u;
    return 1;
}

void c3r2_close(u8 *fil)
{
    close_fil(fil);
}

#if C3R2_FMT == 3

int c3r2_open(u8 *fil, u8 *scratch, u32 scratch_n, u32 *rate, u16 *channels, u32 *data_bytes)
{
    u8 hdr[44];
    u32 remain, nbytes;
    (void)scratch;
    (void)scratch_n;
    zero_fil(fil);
    *rate = 0;
    *channels = 0;
    *data_bytes = 0;
    if (!fw_file_open(fil, SRC, FA_READ))
        return 0;
    if (!read_full(fil, hdr, 44) || !riff_ok(hdr, &remain) || remain < 32u)
        goto bad;
    if (hdr[12] != 'f' || hdr[13] != 'm' || hdr[14] != 't' || hdr[15] != ' ')
        goto bad;
    if (rd32(hdr + 16) != 16u)
        goto bad;
    if (!pcm16_fields(hdr + 20, rate, channels))
        goto bad;
    if (hdr[36] != 'd' || hdr[37] != 'a' || hdr[38] != 't' || hdr[39] != 'a')
        goto bad;
    nbytes = rd32(hdr + 40);
    if (!data_bytes_ok(nbytes, *channels))
        goto bad;
    *data_bytes = nbytes;
    return 1;
bad:
    close_fil(fil);
    return 0;
}

#elif C3R2_FMT == 2

int c3r2_open(u8 *fil, u8 *scratch, u32 scratch_n, u32 *rate, u16 *channels, u32 *data_bytes)
{
    u8 top[12], chdr[8], fmt[16];
    u32 remain, sz, extra, nbytes, padded;
    zero_fil(fil);
    *rate = 0;
    *channels = 0;
    *data_bytes = 0;
    if (!fw_file_open(fil, SRC, FA_READ))
        return 0;
    if (!read_full(fil, top, 12) || !riff_ok(top, &remain))
        goto bad;
    if (remain < 8u || !read_full(fil, chdr, 8))
        goto bad;
    remain -= 8u;
    if (chdr[0] != 'f' || chdr[1] != 'm' || chdr[2] != 't' || chdr[3] != ' ')
        goto bad;
    sz = rd32(chdr + 4);
    padded = (sz & 1u) ? sz + 1u : sz;
    if (sz < 16u || sz > 40u || padded > remain)
        goto bad;
    if (!read_full(fil, fmt, 16) || !pcm16_fields(fmt, rate, channels))
        goto bad;
    extra = sz - 16u;
    if (extra && !skip_bytes(fil, scratch, scratch_n, extra))
        goto bad;
    if ((sz & 1u) && !skip_bytes(fil, scratch, scratch_n, 1u))
        goto bad;
    remain -= padded;
    if (remain < 8u || !read_full(fil, chdr, 8))
        goto bad;
    remain -= 8u;
    if (chdr[0] != 'd' || chdr[1] != 'a' || chdr[2] != 't' || chdr[3] != 'a')
        goto bad;
    nbytes = rd32(chdr + 4);
    if (nbytes > remain || !data_bytes_ok(nbytes, *channels))
        goto bad;
    *data_bytes = nbytes;
    return 1;
bad:
    close_fil(fil);
    return 0;
}

#else

int c3r2_open(u8 *fil, u8 *scratch, u32 scratch_n, u32 *rate, u16 *channels, u32 *data_bytes)
{
    u8 top[12], chdr[8], fmt[16];
    u32 remain, chunks, id, sz, padded;
    int saw_fmt = 0;
    zero_fil(fil);
    *rate = 0;
    *channels = 0;
    *data_bytes = 0;
    if (!fw_file_open(fil, SRC, FA_READ))
        return 0;
    if (!read_full(fil, top, 12) || !riff_ok(top, &remain))
        goto bad;
    for (chunks = 0; chunks < MAX_CHUNKS; chunks++) {
        if (remain < 8u || !read_full(fil, chdr, 8))
            goto bad;
        remain -= 8u;
        id = rd32(chdr);
        sz = rd32(chdr + 4);
        padded = sz;
        if (sz & 1u) {
            if (sz == 0xffffffffu)
                goto bad;
            padded = sz + 1u;
        }
        if (padded > remain)
            goto bad;
        if (id == 0x20746d66u) {
            u32 extra;
            if (saw_fmt || sz < 16u)
                goto bad;
            if (!read_full(fil, fmt, 16) || !pcm16_fields(fmt, rate, channels))
                goto bad;
            extra = sz - 16u;
            if (extra > 256u || !skip_bytes(fil, scratch, scratch_n, extra))
                goto bad;
            if ((sz & 1u) && !skip_bytes(fil, scratch, scratch_n, 1u))
                goto bad;
            saw_fmt = 1;
            remain -= padded;
        } else if (id == 0x61746164u) {
            if (!saw_fmt || !data_bytes_ok(sz, *channels))
                goto bad;
            *data_bytes = sz;
            return 1;
        } else {
            if (!skip_bytes(fil, scratch, scratch_n, padded))
                goto bad;
            remain -= padded;
        }
    }
bad:
    close_fil(fil);
    return 0;
}

#endif

int c3r2_pull(u8 *fil, u8 *dst, u32 dst_n, u32 *data_bytes, u16 channels, u32 *frames_out)
{
    u32 block, n;
    *frames_out = 0;
    if (!fil || !dst || !data_bytes || !channels)
        return 0;
    block = (u32)channels * 2u;
    n = *data_bytes;
    if (n > dst_n)
        n = dst_n;
    if (n > CHUNK)
        n = CHUNK;
    n -= n % block;
    if (!n)
        return 0;
    if (!read_full(fil, dst, n)) {
        close_fil(fil);
        *data_bytes = 0;
        return 0;
    }
    *data_bytes -= n;
    *frames_out = n / block;
    return 1;
}
