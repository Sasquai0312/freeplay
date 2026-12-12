# A2I §6/§13: allocator concurrency

**Not established. Device allocation gate remains BLOCKED.**

Unchanged from A2H:

- `__malloc_lock` / `__malloc_unlock` are empty (`bx lr`).
- No interrupt masking in `_malloc_r` / `_sbrk`.
- Audio Lab: one thread-mode `_malloc_r` per `cfw_ram` lifetime.
- NULL-on-failure ≠ protection against concurrent free-list mutation.
- Vectors 116 / 128 / 129 still admit over-approximate allocator reach.

A2I adds no allocation paths. Destination/source binding are stack/UI-field checks only.
