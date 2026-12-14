/* Isolated size probe. Not a production reader and not linked into an image.
 * Calls are extern so only the call sites and the checks are in this object. */
typedef unsigned int u32;
typedef unsigned short u16;
typedef unsigned char u8;
typedef int s32;

struct alr_state;
struct alr_event;
extern int fw_file_open(void *f, const char *path, u32 mode);
extern s32 fw_file_read(void *f, void *buf, u32 n);
extern int fw_file_close(void *f);
extern int alr_process(struct alr_state *s, const short *pcm, u32 frames,
                       struct alr_event *ev, u32 cap, u32 *n);
extern void alr_cancel(struct alr_state *s);

#define FILE_OBJ 0x70
#define FA_READ 0x01
#define CHUNK 1024

static u8 wrap[FILE_OBJ];
static u8 scratch[CHUNK];
static u32 data_left;
static u16 channels;
static u16 rate_ok;
static u8 phase; /* 0 idle, 1 run, 2 done, 3 fail */
static const char SRC[] = "/AudioLab/source.wav";

static void fail(void)
{
    phase = 3;
    data_left = 0;
    fw_file_close(wrap);
}

static int read_full(void *dst, u32 n)
{
    u8 *p = dst;
    while (n) {
        s32 g = fw_file_read(wrap, p, n > CHUNK ? CHUNK : n);
        if (g <= 0)
            return 0;
        p += (u32)g;
        n -= (u32)g;
    }
    return 1;
}

static int skip_chunk(u32 n)
{
    if (n & 1u)
        n += 1u;
    while (n) {
        u32 k = n > CHUNK ? CHUNK : n;
        if (!read_full(scratch, k))
            return 0;
        n -= k;
    }
    return 1;
}

static int pcm16_ok(u16 tag, u16 ch, u16 bits, u32 rate, u32 nbytes)
{
    u32 block;
    if (tag != 1 || (ch != 1 && ch != 2) || bits != 16)
        return 0;
    if (rate < 8000 || rate > 96000)
        return 0;
    block = (u32)ch * 2u;
    if (!block || nbytes % block || nbytes / block > 10000000u)
        return 0;
    return 1;
}

int reader_open(void)
{
    u32 i;
    u8 hdr[12];
    for (i = 0; i < FILE_OBJ; i++)
        wrap[i] = 0;
    phase = 0;
    data_left = 0;
    if (!fw_file_open(wrap, SRC, FA_READ))
        return 0;
    if (!read_full(hdr, 12))
        goto bad;
    if (hdr[0] != 'R' || hdr[1] != 'I' || hdr[2] != 'F' || hdr[3] != 'F')
        goto bad;
    if (hdr[8] != 'W' || hdr[9] != 'A' || hdr[10] != 'V' || hdr[11] != 'E')
        goto bad;
    for (;;) {
        u8 chdr[8];
        u32 id, sz;
        if (!read_full(chdr, 8))
            goto bad;
        id = (u32)chdr[0] | (u32)chdr[1] << 8 | (u32)chdr[2] << 16 | (u32)chdr[3] << 24;
        sz = (u32)chdr[4] | (u32)chdr[5] << 8 | (u32)chdr[6] << 16 | (u32)chdr[7] << 24;
        if (id == 0x20746d66u) {
            u8 fmt[16];
            u16 tag, ch, bits;
            u32 rate;
            if (sz < 16 || !read_full(fmt, 16))
                goto bad;
            tag = (u16)fmt[0] | (u16)fmt[1] << 8;
            ch = (u16)fmt[2] | (u16)fmt[3] << 8;
            rate = (u32)fmt[4] | (u32)fmt[5] << 8 | (u32)fmt[6] << 16 | (u32)fmt[7] << 24;
            bits = (u16)fmt[14] | (u16)fmt[15] << 8;
            if (sz > 16 && !skip_chunk(sz - 16))
                goto bad;
            if (!pcm16_ok(tag, ch, bits, rate, 2))
                goto bad;
            channels = ch;
            rate_ok = 1;
        } else if (id == 0x61746164u) {
            if (!rate_ok || !pcm16_ok(1, channels, 16, 44100, sz))
                goto bad;
            data_left = sz;
            phase = 1;
            return 1;
        } else if (!skip_chunk(sz)) {
            goto bad;
        }
    }
bad:
    fail();
    return 0;
}

int reader_tick(struct alr_state *st, struct alr_event *ev, u32 cap, short *buf)
{
    u32 n, frames, got = 0;
    if (phase != 1)
        return phase == 2 ? 1 : 0;
    n = data_left > CHUNK ? CHUNK : data_left;
    if (!n) {
        phase = 2;
        fw_file_close(wrap);
        return 1;
    }
    if (!read_full(buf, n)) {
        fail();
        return 0;
    }
    data_left -= n;
    frames = n / (2u * channels);
    if (alr_process(st, buf, frames, ev, cap, &got) != 0) {
        fail();
        return 0;
    }
    return 1;
}

void reader_cancel(struct alr_state *st)
{
    if (phase == 1)
        alr_cancel(st);
    if (phase == 1 || phase == 3)
        fw_file_close(wrap);
    phase = 0;
    data_left = 0;
}

int reader_publish(u8 *dest_valid)
{
    if (phase != 2)
        return 0;
    *dest_valid = 1;
    return 1;
}
