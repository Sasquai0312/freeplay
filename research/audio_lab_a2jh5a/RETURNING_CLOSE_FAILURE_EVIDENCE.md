# Returning native close failure (H5-D10)

- `close_arm` on second `f_close` → result 9; fired=1.
- Open occurred; phase CANCELLED; preview invalid; dest unchanged; later Generate DONE.
- No physical FS/DMA termination claimed. Evidence: `evidence/D10.json`.
