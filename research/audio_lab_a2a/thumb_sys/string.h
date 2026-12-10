/* Minimal freestanding stubs for isolated Thumb object compile of A1 DSP. */
#ifndef AL_THUMB_STRING_H
#define AL_THUMB_STRING_H
#include <stddef.h>
void *memset(void *s, int c, size_t n);
void *memcpy(void *d, const void *s, size_t n);
void *memmove(void *d, const void *s, size_t n);
size_t strlen(const char *s);
#endif
