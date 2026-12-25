/* Isolated Play+ harness. No firmware hooks. Results land in the mailbox. */
#include "session.h"

#define STACK_PAINT 0xA5u
#define STACK_BYTES 8192u

struct cap2b_mail {
    uint32_t magic;
    uint32_t rc;
    uint32_t digest;
    uint32_t loops;
    uint32_t keeps;
    uint32_t frames;
    uint32_t sizeof_cap1;
    uint32_t stack_used;
    uint32_t callback_calls;
    uint32_t align_ch0;
    uint32_t guard_ok;
};

extern uint8_t __stack_limit[];
extern uint8_t __stack_top[];
extern uint8_t __pcm[];
extern struct cap2b_mail __mail;

static struct cap1 g_engine;

static uint32_t stack_used(void)
{
    uint8_t *p = __stack_limit;
    while (p < __stack_top && *p == STACK_PAINT)
        p++;
    return (uint32_t)(__stack_top - p);
}

static int guards_hold(const struct cap1 *e)
{
    for (uint8_t i = 0; i < CAP1_BUFFERS; i++) {
        const struct cap1_buf *b = &e->buf[i];
        uint32_t tail = e->guard + e->capacity;
        if (!b->ch[0] || !b->ch[1])
            return 0;
        for (uint32_t g = 0; g < e->guard; g++) {
            if (b->ch[0][g] || b->ch[1][g] || b->ch[0][tail + g] || b->ch[1][tail + g])
                return 0;
        }
    }
    return 1;
}

void harness_main(void)
{
    uint32_t bytes = cap1_bytes_needed(120000u, CAP1_GUARD_FRAMES);
    uint32_t digest = 0;
    uint32_t sp;
    int rc;
    __asm__ volatile("mov %0, sp" : "=r"(sp));
    /* Paint only the unused stack below this frame. */
    if (sp > (uint32_t)(uintptr_t)__stack_limit + 64u) {
        uint8_t *p = __stack_limit;
        uint8_t *end = (uint8_t *)(uintptr_t)(sp - 64u);
        while (p < end)
            *p++ = STACK_PAINT;
    }
    rc = cap2b_session(&g_engine, __pcm, bytes, &digest);
    __mail.magic = 0x43324231u;
    __mail.rc = (uint32_t)rc;
    __mail.digest = digest;
    __mail.loops = g_engine.loops;
    __mail.keeps = g_engine.keeps;
    __mail.frames = g_engine.have_kept ? cap1_buffer(&g_engine, g_engine.kept_idx)->frames : 0u;
    __mail.sizeof_cap1 = (uint32_t)sizeof(struct cap1);
    __mail.stack_used = stack_used();
    __mail.callback_calls = g_engine.callback_calls;
    __mail.align_ch0 = g_engine.buf[0].ch[0] ? ((uint32_t)(uintptr_t)g_engine.buf[0].ch[0] & 3u) : 0xffu;
    __mail.guard_ok = (uint32_t)guards_hold(&g_engine);
}

void _start(void)
{
    harness_main();
    for (;;)
        ;
}
