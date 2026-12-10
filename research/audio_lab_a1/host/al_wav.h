/* Host-only sequential WAV reader. Not a claim of native SD seek/read support. */
#ifndef AL_WAV_H
#define AL_WAV_H

#include "audio_lab.h"
#include <stdio.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef struct al_wav_source {
    FILE *fp;
    al_source_info info;
    uint32_t data_bytes_remaining;
    uint32_t frames_remaining; /* 0xFFFFFFFF if unknown */
    int eof;
    volatile int cancel;
    int owns_fp;
} al_wav_source;

/* Open 16-bit PCM WAV (mono/stereo). Walks RIFF chunks; rejects unsupported formats. */
al_status al_wav_open(al_wav_source *w, const char *path);
al_status al_wav_open_file(al_wav_source *w, FILE *fp, int take_ownership);
void al_wav_close(al_wav_source *w);
void al_wav_as_source(al_wav_source *w, al_source *out);
void al_wav_cancel(al_wav_source *w);

#ifdef __cplusplus
}
#endif
#endif
