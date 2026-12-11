#pragma once
/* Freestanding: the only libc entry the rhythm engine uses (defined in cfw/src/genesis_audio.c). */
#include <stddef.h>
void *memset(void *s, int c, size_t n);
