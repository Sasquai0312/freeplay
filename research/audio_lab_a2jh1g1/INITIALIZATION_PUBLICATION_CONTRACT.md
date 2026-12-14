# Initialization and publication contract

Defined for the proposed handshake. **Not implemented.**

## Required properties

1. A reset-sensitive marker must distinguish the current allocator lifetime from retained CFW state.
2. Marker mismatch must invalidate old owner roots through the existing `cfw_ram_check` zero path.
3. CFW initialization (zero + stamp layout) must complete before the new ownership relationship becomes valid.
4. The handshake must not advertise valid ownership while the block is being zeroed.
5. Repeated ordinary checks must not clear valid current owners.
6. Matching magic or pointer address alone must not establish ownership.

## Ordering

1. Stock `.bss` clear (including any future partner word).
2. First `cfw_ram_check`: if layout mismatch, backward time, **or partner mismatch** → zero block, stamp layout, publish partner, stamp `alive_ms`.
3. Only after publish may `pages` / Genesis / session allocate into the current lifetime.
4. Interrupt-side predicates must treat unpublished / mismatched state as not live.

## Status

The contract is sound as a design. It cannot be instantiated without a qualified partner marker. No code was written against it.
