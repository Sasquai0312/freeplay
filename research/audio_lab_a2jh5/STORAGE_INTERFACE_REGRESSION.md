# A2J-H5 storage-interface regression

Logical acquisition/lifetime on the H4 image (not physical DMA):

- Returning open / 80-byte read / trailing-byte EOF: exercised via valid Generate (**PASS** H5-B02/B03).
- Trailing-data and truncated fixtures: **PASS** H5-D05/D06.
- Returning read inject: **PASS** H5-D09; close inject **PARTIAL** (arm incomplete).
- Snapshot publication after validation / release on failure: covered by B/D phase transitions.
- Application stack buffers vs sector-transfer destinations: H3 distinction preserved; not re-opened.

Physical completion-event producer / DMA quiescence remain deferred-not-waived.
