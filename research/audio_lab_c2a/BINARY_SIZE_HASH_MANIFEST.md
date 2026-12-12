# C2-A binary size and hash manifest

Ceiling **63 488 B**. Toolchain Clang 18.1.3. verify.py `30019d8d…`.

| Mode | Ext B | Margin | tbb | ppf sha256 | report sha256 |
|---|---|---|---|---|---|
| C1 reference | 63 468 | +20 | 19 | `6caa65a6c925fc6e0b1a2dfe012c7dff599681ccfff680e270ced7fa3adb9fce` | `1e9666d585aa05393e881d6ab609563a49bcf364f3100c0d8f63051f2932eebc` |
| c2noj (not selected) | 62 984 | +504 | 0 | `85611cd2f8957061074d7e1beeec8fe1059b56839b1d101b5d71bc518de7065e` | `9b64963672642a751342c3e6fd31e2c9ea4433c4fefb0f5b8756977490052555` |
| **c2noj_keep (adopted offline)** | **63 056** | **+432** | **0** | `4485aa14846ca020181290f01e0e5e18a3cb4b4ade790a75e64f78da09fb70e0` | `b47ef644b09403342db5d5dc5ebb12c16efdace79adb88c8e839c935eb89173f` |

C2-A clean rebuilds reproduced C2-S hashes. Transient `.ppf` shredded after digest; reconstruct via `tools/c2a_reconstruct_ppf.py` + `patch.json` if needed.
