/* Extra compiler runtime not already provided by cfw/src/genesis_aeabi.c.
 * genesis_aeabi already supplies __aeabi_memcpy/memmove/memset. */
typedef unsigned long long u64;
typedef unsigned int u32;

typedef struct {
    u64 quot;
    u64 rem;
} a2d_uldiv_t;

a2d_uldiv_t __aeabi_uldivmod(u64 n, u64 d)
{
    a2d_uldiv_t o;
    u64 q = 0, bit = 1;
    o.quot = 0;
    o.rem = n;
    if (!d)
        return o;
    while (bit && d < n && !(d >> 63)) {
        d <<= 1;
        bit <<= 1;
    }
    while (bit) {
        if (n >= d) {
            n -= d;
            q |= bit;
        }
        bit >>= 1;
        d >>= 1;
    }
    o.quot = q;
    o.rem = n;
    return o;
}

float __aeabi_ul2f(u64 x)
{
    if (x <= 0xffffffffu)
        return (float)(u32)x;
    return (float)(u32)(x >> 32) * 4294967296.0f + (float)(u32)x;
}
