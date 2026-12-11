/* Compiler runtime for the compact rhythm engine on Thumb hard-float, per the Arm run-time ABI
 * (RTABI): helpers use the base (soft-float) procedure call standard.
 *   __aeabi_uldivmod: n in r0:r1, d in r2:r3 -> quotient r0:r1, remainder r2:r3 (a C function
 *     returning a struct would take a hidden result pointer in r0 instead, so this is a naked
 *     trampoline around a plain C helper).
 *   __aeabi_ul2f: result in r0, not s0.
 * memcpy/memmove/memset helpers come from cfw/src/genesis_aeabi.c. */
typedef unsigned long long u64;
typedef unsigned int u32;

__attribute__((used)) u64 a2e_udivmod64(u64 n, u64 d, u64 *rem)
{
    u64 q = 0, bit = 1;
    if (!d) {
        *rem = n;
        return 0;
    }
    while (d < n && !(d >> 63)) {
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
    *rem = n;
    return q;
}

__attribute__((naked)) void __aeabi_uldivmod(void)
{
    __asm volatile(
        "push {r4, lr}\n"
        "sub sp, sp, #16\n"
        "add r4, sp, #8\n"
        "str r4, [sp]\n"
        "bl a2e_udivmod64\n"
        "ldrd r2, r3, [sp, #8]\n"
        "add sp, sp, #16\n"
        "pop {r4, pc}\n");
}

__attribute__((pcs("aapcs"))) float __aeabi_ul2f(u64 x)
{
    if (x <= 0xffffffffu)
        return (float)(u32)x;
    return (float)(u32)(x >> 32) * 4294967296.0f + (float)(u32)x;
}
