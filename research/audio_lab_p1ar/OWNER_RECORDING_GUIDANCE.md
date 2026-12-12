# Owner recording guidance (not an install authorization)

Do **not** install or execute a diagnostic package from P1A-R. Packaging is **BLOCKED**.

If a future authorized package exists, record under several representative projects:

1. Firmware identity and recovery artifacts present.
2. Heap validity status (`OK` vs bad/unstable/cycle/limit).
3. Aggregate free bytes, largest chunk, free-chunk count, headroom.
4. Whether 1264-byte Audio Lab chunk could fit **at that instant** (`Y`/`N`).
5. Note explicitly: fit ≠ allocator concurrency safety.

Abort if unexpected allocation attribution, invalid metadata storms, frozen UI, audio faults, or missing recovery artifacts.
