# P1A-S firmware size and hash manifest

Ceiling **63 488 B**. Toolchain Clang 18.1.3. verify.py `30019d8d…`. TBB **0**.

| Image | Ext B | Margin | ppf sha256 |
|---|---|---|---|
| C2-A c2noj_keep baseline | 63 056 | +432 | `4485aa14846ca020181290f01e0e5e18a3cb4b4ade790a75e64f78da09fb70e0` |
| P1A-S diag (numeric capture) | **63 484** | **+4** | `d1d0c30edd581532d9bf7b4680a2f8bdab33b1ea81dbad127aa86423091933fc` |
| Net executable growth | **+428** | | |

Report sha256 (diag): `25fa3eb3b19b71f559ed6f6d01dd33e5b50eb5f89af6e5677368b50ebb1c6a72`.

Writable: +36 B on Genesis UI object. Stack: probe locals only. Cycle cost: not quantified.

Audio Lab `gc_keep` (five symbols) preserved; `genesis_audio_step` present in link map.
