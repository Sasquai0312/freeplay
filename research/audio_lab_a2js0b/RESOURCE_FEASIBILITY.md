# Resource feasibility

Measured historical values, unchanged: extension 63,284 bytes, margin 204, reserve 2,048, session 1,256, allocator chunk 1,264. Nothing was linked. The reserve stays 2,048.

No acquisition strategy is supported yet, so there is no implementation cost to compile. Estimates, if a later phase adopted the behavior this run actually saw:

| Addition | Estimate |
|---|---|
| A cursor check against `0x20004d14` and `0x20004d18` | A few loads. Not compiled. Likely inside the 204-byte margin if it is only that. Not measured. |
| Holding the edit lock across analysis | Not recommended. It masks NVIC interrupt 0 for the whole analysis and does not stop the main-thread import writer. |
| Extra RAM for a PCM copy | Not required by the playback result. Import already wrote the bytes. Copying them would be a different design and was not sized. |
| File streaming | Still unmeasured against the 204-byte margin. Not the path this run tested. |

The boot allocation of 28,466,804 bytes is native SDRAM, not Audio Lab heap. Audio Lab does not need to reserve it.
