/* Minimal freestanding math decls for Thumb object spike (soft/hard float later). */
#ifndef AL_THUMB_MATH_H
#define AL_THUMB_MATH_H
float sqrtf(float x);
float fabsf(float x);
float log2f(float x);
float log10f(float x);
float powf(float x, float y);
float sinf(float x);
float cosf(float x);
long int lrintf(float x);
#endif
