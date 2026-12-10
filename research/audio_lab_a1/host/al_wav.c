#include "al_wav.h"
#include <string.h>

static uint16_t rd_u16(const uint8_t *p)
{
    return (uint16_t)(p[0] | (p[1] << 8));
}

static uint32_t rd_u32(const uint8_t *p)
{
    return (uint32_t)(p[0] | (p[1] << 8) | (p[2] << 16) | (p[3] << 24));
}

static al_status wav_info(void *ctx, al_source_info *out)
{
    al_wav_source *w = (al_wav_source *)ctx;
    *out = w->info;
    return AL_OK;
}

static al_status wav_read(void *ctx, int16_t *interleaved, uint32_t *nframes)
{
    al_wav_source *w = (al_wav_source *)ctx;
    uint32_t want = *nframes;
    uint32_t bytes_per_frame;
    uint32_t bytes_want;
    size_t got;
    if (w->cancel)
        return AL_ERR_CANCELLED;
    if (w->eof || !w->fp) {
        *nframes = 0;
        return AL_OK;
    }
    bytes_per_frame = (uint32_t)w->info.channels * 2u;
    if (w->frames_remaining != 0xFFFFFFFFu && want > w->frames_remaining)
        want = w->frames_remaining;
    bytes_want = want * bytes_per_frame;
    if (bytes_want > w->data_bytes_remaining)
        bytes_want = w->data_bytes_remaining - (w->data_bytes_remaining % bytes_per_frame);
    want = bytes_want / bytes_per_frame;
    if (want == 0) {
        w->eof = 1;
        *nframes = 0;
        return AL_OK;
    }
    got = fread(interleaved, 1, bytes_want, w->fp);
    if (got == 0) {
        w->eof = 1;
        *nframes = 0;
        if (ferror(w->fp))
            return AL_ERR_IO;
        return AL_OK;
    }
    if (got % bytes_per_frame != 0) {
        /* truncated frame */
        w->eof = 1;
        *nframes = (uint32_t)(got / bytes_per_frame);
        w->data_bytes_remaining = 0;
        return *nframes ? AL_OK : AL_ERR_TRUNCATED;
    }
    want = (uint32_t)(got / bytes_per_frame);
    w->data_bytes_remaining -= (uint32_t)got;
    if (w->frames_remaining != 0xFFFFFFFFu)
        w->frames_remaining -= want;
    if (w->data_bytes_remaining < bytes_per_frame)
        w->eof = 1;
    *nframes = want;
    return AL_OK;
}

static int wav_cancelled(void *ctx)
{
    return ((al_wav_source *)ctx)->cancel != 0;
}

static const al_source_vt wav_vt = {wav_info, wav_read, wav_cancelled};

al_status al_wav_open_file(al_wav_source *w, FILE *fp, int take_ownership)
{
    uint8_t hdr[12];
    uint16_t audio_format = 0, channels = 0, bits = 0, block_align = 0;
    uint32_t rate = 0;
    int have_fmt = 0;
    uint32_t data_size = 0;
    int have_data = 0;

    if (!w || !fp)
        return AL_ERR_PARAM;
    memset(w, 0, sizeof(*w));
    w->fp = fp;
    w->owns_fp = take_ownership;
    w->frames_remaining = 0xFFFFFFFFu;

    if (fread(hdr, 1, 12, fp) != 12)
        return AL_ERR_TRUNCATED;
    if (memcmp(hdr, "RIFF", 4) != 0 || memcmp(hdr + 8, "WAVE", 4) != 0)
        return AL_ERR_FORMAT;

    while (!have_data) {
        uint8_t ch[8];
        uint32_t sz, skip;
        long payload_pos;
        if (fread(ch, 1, 8, fp) != 8)
            return have_fmt ? AL_ERR_TRUNCATED : AL_ERR_FORMAT;
        sz = rd_u32(ch + 4);
        payload_pos = ftell(fp);
        if (payload_pos < 0)
            return AL_ERR_IO;

        if (memcmp(ch, "fmt ", 4) == 0) {
            uint8_t fmt[16];
            if (sz < 16)
                return AL_ERR_FORMAT;
            if (fread(fmt, 1, 16, fp) != 16)
                return AL_ERR_TRUNCATED;
            audio_format = rd_u16(fmt + 0);
            channels = rd_u16(fmt + 2);
            rate = rd_u32(fmt + 4);
            block_align = rd_u16(fmt + 12);
            bits = rd_u16(fmt + 14);
            skip = sz - 16;
            if (skip) {
                if (fseek(fp, (long)skip, SEEK_CUR) != 0)
                    return AL_ERR_IO;
            }
            if (sz & 1u) {
                if (fseek(fp, 1, SEEK_CUR) != 0)
                    return AL_ERR_IO;
            }
            have_fmt = 1;
            if (audio_format != 1)
                return AL_ERR_UNSUPPORTED;
            if (bits != 16)
                return AL_ERR_UNSUPPORTED;
            if (channels < 1 || channels > 2)
                return AL_ERR_UNSUPPORTED;
            if (rate < 8000 || rate > 96000)
                return AL_ERR_UNSUPPORTED;
            if (block_align != channels * 2)
                return AL_ERR_FORMAT;
        } else if (memcmp(ch, "data", 4) == 0) {
            if (!have_fmt)
                return AL_ERR_FORMAT;
            data_size = sz;
            have_data = 1;
            /* leave file positioned at start of PCM */
            break;
        } else {
            /* skip unknown chunk + pad byte */
            skip = sz + (sz & 1u);
            if (fseek(fp, (long)skip, SEEK_CUR) != 0)
                return AL_ERR_IO;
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

al_status al_wav_open(al_wav_source *w, const char *path)
{
    FILE *fp;
    al_status st;
    if (!path)
        return AL_ERR_PARAM;
    fp = fopen(path, "rb");
    if (!fp)
        return AL_ERR_IO;
    st = al_wav_open_file(w, fp, 1);
    if (st != AL_OK) {
        fclose(fp);
        w->fp = NULL;
        w->owns_fp = 0;
    }
    return st;
}

void al_wav_close(al_wav_source *w)
{
    if (!w)
        return;
    if (w->owns_fp && w->fp)
        fclose(w->fp);
    w->fp = NULL;
    w->owns_fp = 0;
}

void al_wav_as_source(al_wav_source *w, al_source *out)
{
    out->vt = &wav_vt;
    out->ctx = w;
}

void al_wav_cancel(al_wav_source *w)
{
    if (w)
        w->cancel = 1;
}
