/* Freestanding stubs so A1 DSP objects can be size-linked offline.
 * Not for firmware execution. Soft implementations are incorrect — link size only. */
#include <stddef.h>

void *memset(void *s, int c, size_t n)
{
    unsigned char *p = (unsigned char *)s;
    while (n--)
        *p++ = (unsigned char)c;
    return s;
}

void *memcpy(void *d, const void *s, size_t n)
{
    unsigned char *dd = (unsigned char *)d;
    const unsigned char *ss = (const unsigned char *)s;
    while (n--)
        *dd++ = *ss++;
    return d;
}

void *memmove(void *d, const void *s, size_t n)
{
    unsigned char *dd = (unsigned char *)d;
    const unsigned char *ss = (const unsigned char *)s;
    if (dd < ss) {
        while (n--)
            *dd++ = *ss++;
    } else {
        dd += n;
        ss += n;
        while (n--)
            *--dd = *--ss;
    }
    return d;
}

void *__aeabi_memcpy(void *d, const void *s, size_t n)
{
    return memcpy(d, s, n);
}

int abs(int x)
{
    return x < 0 ? -x : x;
}

float fabsf(float x)
{
    return x < 0.0f ? -x : x;
}
float sqrtf(float x)
{
    return x;
}
float log2f(float x)
{
    (void)x;
    return 0.0f;
}
float log10f(float x)
{
    (void)x;
    return 0.0f;
}
float powf(float x, float y)
{
    (void)y;
    return x;
}
float sinf(float x)
{
    (void)x;
    return 0.0f;
}
float cosf(float x)
{
    (void)x;
    return 0.0f;
}
long int lrintf(float x)
{
    return (long int)x;
}
