# Next action

`A2JH1E_EXECUTION_CONTEXT_PARTIAL`

Stop for owner review.

The one next action is an owner decision on the stock residual, not another acquisition design and not a link. The residual is specific: `__malloc_lock` and `__malloc_unlock` are `bx lr`, and the only unresolved allocator candidates are the indirect call at `0x600b1182` (exception 116) and the USB class layer under exceptions 128 and 129.

No Audio Lab change closes that residual. A mask around `genesis_heap_fits` ends before `fw_file_open`. A mask around all of `fw_file_open` includes the filesystem open and is not the proposed boundary. Replacing the two lock tails with a PRIMASK section, and extending that section only until `operator new` returns, is an allocator and `fw_file_open` change. It is not authorized here, it was not linked, and it still leaves the three indirect handlers unnamed.

Until the owner accepts that residual or authorizes that stock change, do not start a corrective prototype and do not open a new reverse-engineering pass over the USB class layer.
