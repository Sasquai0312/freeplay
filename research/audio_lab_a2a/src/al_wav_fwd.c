/* Forward-only WAV reader: RIFF traversal via sequential fread only (no fseek).
 * Host FILE* I/O. Does not claim native SD seek support (A0 Route C PARTIAL). */
#include "al_native_source.h"
#include <stdio.h>
#include <string.h>

static uint16_t rd_u16(const uint8_t *p)
{
    return (uint16_t)(p[0] | (p[1] << 8));
}

static uint32_t rd_u32(const uint8_t *p)
{
    return (uint32_t)(p[0] | (p[1] << 8) | (p[2] << 16) | (p[3] << 24));
}

static al_status skip_bytes(FILE *fp, uint32_t n)
{
    uint8_t buf[256];
    while (n) {
        size_t chunk = n > sizeof(buf) ? sizeof(buf) : n;
        if (fread(buf, 1, chunk, fp) != chunk)
            return AL_ERR_TRUNCATED;
        n -= (uint32_t)chunk;
    }
    return AL_OK;
}

static al_status wav_info(void *ctx, al_source_info *out)
{
    al_wav_fwd *w = (al_wav_fwd *)ctx;
    *out = w->info;
    return AL_OK;
}

static al_status wav_read(void *ctx, int16_t *interleaved, uint32_t *nframes)
{
    al_wav_fwd *w = (al_wav_fwd *)ctx;
    uint32_t want = *nframes;
    uint32_t bpf;
    uint32_t bytes_want;
    size_t got;
    FILE *fp = (FILE *)w->fp;
    if (w->cancel)
        return AL_ERR_CANCELLED;
    if (w->eof || !fp) {
        *nframes = 0;
        return AL_OK;
    }
    bpf = (uint32_t)w->info.channels * 2u;
    if (w->frames_remaining != 0xFFFFFFFFu && want > w->frames_remaining)
        want = w->frames_remaining;
    bytes_want = want * bpf;
    if (bytes_want > w->data_bytes_remaining)
        bytes_want = w->data_bytes_remaining - (w->data_bytes_remaining % bpf);
    want = bytes_want / bpf;
    if (want == 0) {
        w->eof = 1;
        *nframes = 0;
        return AL_OK;
    }
    got = fread(interleaved, 1, bytes_want, fp);
    if (got == 0) {
        w->eof = 1;
        *nframes = 0;
        return ferror(fp) ? AL_ERR_IO : AL_OK;
    }
    if (got % bpf != 0) {
        w->eof = 1;
        *nframes = (uint32_t)(got / bpf);
        w->data_bytes_remaining = 0;
        return *nframes ? AL_OK : AL_ERR_TRUNCATED;
    }
    want = (uint32_t)(got / bpf);
    w->data_bytes_remaining -= (uint32_t)got;
    if (w->frames_remaining != 0xFFFFFFFFu)
        w->frames_remaining -= want;
    if (w->data_bytes_remaining < bpf)
        w->eof = 1;
    *nframes = want;
    return AL_OK;
}

static int wav_cancelled(void *ctx)
{
    return ((al_wav_fwd *)ctx)->cancel != 0;
}

static const al_source_vt wav_vt = {wav_info, wav_read, wav_cancelled};

al_status al_wav_fwd_open(al_wav_fwd *w, const char *path)
{
    FILE *fp;
    uint8_t hdr[12];
    uint16_t audio_format = 0, channels = 0, bits = 0, block_align = 0;
    uint32_t rate = 0;
    int have_fmt = 0;
    uint32_t data_size = 0;

    if (!w || !path)
        return AL_ERR_PARAM;
    memset(w, 0, sizeof(*w));
    fp = fopen(path, "rb");
    if (!fp)
        return AL_ERR_IO;
    w->fp = fp;
    w->owns_fp = 1;
    w->frames_remaining = 0xFFFFFFFFu;

    if (fread(hdr, 1, 12, fp) != 12) {
        al_wav_fwd_close(w);
        return AL_ERR_TRUNCATED;
    }
    if (memcmp(hdr, "RIFF", 4) != 0 || memcmp(hdr + 8, "WAVE", 4) != 0) {
        al_wav_fwd_close(w);
        return AL_ERR_FORMAT;
    }

    for (;;) {
        uint8_t ch[8];
        uint32_t sz;
        al_status st;
        if (fread(ch, 1, 8, fp) != 8) {
            al_wav_fwd_close(w);
            return have_fmt ? AL_ERR_TRUNCATED : AL_ERR_FORMAT;
        }
        sz = rd_u32(ch + 4);
        if (memcmp(ch, "fmt ", 4) == 0) {
            uint8_t fmt[16];
            if (sz < 16) {
                al_wav_fwd_close(w);
                return AL_ERR_FORMAT;
            }
            if (fread(fmt, 1, 16, fp) != 16) {
                al_wav_fwd_close(w);
                return AL_ERR_TRUNCATED;
            }
            audio_format = rd_u16(fmt + 0);
            channels = rd_u16(fmt + 2);
            rate = rd_u32(fmt + 4);
            block_align = rd_u16(fmt + 12);
            bits = rd_u16(fmt + 14);
            st = skip_bytes(fp, sz - 16 + (sz & 1u));
            if (st != AL_OK) {
                al_wav_fwd_close(w);
                return st;
            }
            have_fmt = 1;
            if (audio_format != 1 || bits != 16 || channels < 1 || channels > 2 || rate < 8000 ||
                rate > 96000 || block_align != channels * 2) {
                al_wav_fwd_close(w);
                return AL_ERR_UNSUPPORTED;
            }
        } else if (memcmp(ch, "data", 4) == 0) {
            if (!have_fmt) {
                al_wav_fwd_close(w);
                return AL_ERR_FORMAT;
            }
            data_size = sz;
            break;
        } else {
            st = skip_bytes(fp, sz + (sz & 1u));
            if (st != AL_OK) {
                al_wav_fwd_close(w);
                return st;
            }
        }
    }

    w->info.sample_rate = rate;
    w->info.channels = channels;
    w->info.bits = bits;
    w->info.frame_count = data_size / (channels * 2u);
    w->data_bytes_remaining = data_size;
    w->frames_remaining = w->info.frame_count;
    return AL_OK;
}

void al_wav_fwd_close(al_wav_fwd *w)
{
    if (!w)
        return;
    if (w->owns_fp && w->fp)
        fclose((FILE *)w->fp);
    w->fp = NULL;
    w->owns_fp = 0;
}

void al_wav_fwd_as_source(al_wav_fwd *w, al_source *out)
{
    out->vt = &wav_vt;
    out->ctx = w;
}

void al_wav_fwd_cancel(al_wav_fwd *w)
{
    if (w)
        w->cancel = 1;
}
