# Serialization that exists

| Mechanism | What it covers | What it does not cover |
|---|---|---|
| One main loop, no RTOS | Thread-mode callers of `_malloc_r` do not run two allocations at once. UI dispatch, the USB task stub, and `fw_file_open` are in that loop | Any exception. PRIMASK was 0 at every hooked entry |
| `__malloc_lock` / `__malloc_unlock` | The call sites inside `_malloc_r` and `_free_r` | Nothing. Both tails are `bx lr` |
| `fw_audio_irq_off` | NVIC ICER0 bit 0, which is the audio DMA IRQ (exception 16) | GPT1, USB, and the allocator |
| USB task at `0x600aacf8` | A main-loop call. In this emulator the body is replaced and returns 0 | The USB interrupt handlers |
| Filesystem calls inside `fw_file_open` | The open happens after `operator new` returns | The heap. A filesystem lock was not identified, and it would not be the free-list lock if it existed |
| `genesis_heap_fits` | A read of the list before the open | Not a reservation. The list can change after it returns |

Main-thread UI does not exclude an asynchronous allocator. The audio callback is a separate context on the device. Its static edges do not reach the allocator, and the emulator's host invocation of `0x13a18` did not enter it either. That closure is for exception 16, not for exceptions 116, 128, and 129.

No existing contract excludes a free-list update from those three exceptions during the inspection or during `_malloc_r`.
