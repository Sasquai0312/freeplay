/* Euclidean Fill (GNI-1). Pulse placement is the validated Genesis rule from
 * genesis/engine/rhythm.c (blob 9e27ae5c34cbbd43c9c5abe5b960d2e976ec93ef):
 * Bresenham buckets. One pulse on 16 steps lands on the last step, matching that
 * function. Its comment says the first pulse is index 0; the code does not.
 * Rotation is part of the Genesis function. GNI-1 fixes rotation at 0, so this
 * copy omits the rotate pass. Host tests compare this function with Genesis at
 * rotate 0. */
#include "slice.h"

int cfw_euclid_hit(u32 steps, u32 pulses, u32 i)
{
    u32 n, bucket = 0;
    if (!steps || steps > 64 || pulses > steps || i >= steps)
        return 0;
    if (!pulses)
        return 0;
    if (pulses == steps)
        return 1;
    for (n = 0; n <= i; n++) {
        bucket += pulses;
        if (bucket >= steps) {
            bucket -= steps;
            if (n == i)
                return 1;
        }
    }
    return 0;
}
