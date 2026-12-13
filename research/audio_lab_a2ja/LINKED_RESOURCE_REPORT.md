# Linked resource report

Production `verify.py` is unchanged: `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`.

The reserve is 2,048 bytes. The usable ceiling is 63,488 bytes (`65536 − 2048`).

| Image | Extension | Margin above the reserve | `tbb` / `tbh` | Container SHA-256 |
|---|---|---|---|---|
| Frozen C2-A `c2noj_keep` | 63,056 | 432 | 0 | `4485aa14846ca020181290f01e0e5e18a3cb4b4ade790a75e64f78da09fb70e0` |
| A2J-A session correction | 63,284 | 204 | 0 | `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c` |

Growth is 228 bytes. 63,284 is under 63,488, so the reserve still holds. The build used `-fno-jump-tables`. `count_tbb.py` reported `tbb_tbh_count 0`. `check_code` reported 0 errors and 0 `tbb`-related errors (`results/suites/check_code.log`).

Report SHA-256 for the corrected link listing: `891ac926cfb0d1818ee80ab72aebf3fcfe797b22c9f824dd5638f19aab704993`.

The inserted span in that listing is `0x60190b00..0x601a0234` (63,284 bytes).

Nothing in this phase weakens the verifier or lowers the reserve. The corrected container is an emulator input. It was not packaged and it is not an install candidate.
