/* A2D dry-link / offline research helpers — not production CFW. */
#ifndef A2D_FREESTANDING_H
#define A2D_FREESTANDING_H

#include <stddef.h>
#include <stdint.h>

/* Local memset for -fno-builtin freestanding objects. */
static inline void *a2d_memset(void *s, int c, size_t n)
{
    unsigned char *p = (unsigned char *)s;
    while (n--)
        *p++ = (unsigned char)c;
    return s;
}

static inline void *a2d_memcpy(void *d, const void *s, size_t n)
{
    unsigned char *dd = (unsigned char *)d;
    const unsigned char *ss = (const unsigned char *)s;
    while (n--)
        *dd++ = *ss++;
    return d;
}

#endif
