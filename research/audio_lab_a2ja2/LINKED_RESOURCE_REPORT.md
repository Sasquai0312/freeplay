# Linked resource report

No A2J-A2 correction was compiled. The image under test is the reconstructed A2J-A container. Its SHA-256 matches the A2J-A record, so the A2J-A link measurement still describes this file.

Production `verify.py` is unchanged: `30019d8dc69d343c5b07fc29c8ee5680b8e23a046cda2c3d351c291bbddadc3d`.

The reserve is 2,048 bytes. The usable ceiling is 63,488 bytes (`65536 − 2048`).

| Image | Extension | Margin above the reserve | `tbb` / `tbh` | Container SHA-256 |
|---|---|---|---|---|
| Frozen C2-A `c2noj_keep` | 63,056 | 432 | 0 | `4485aa14846ca020181290f01e0e5e18a3cb4b4ade790a75e64f78da09fb70e0` |
| A2J-A, reused as the A2J-A2 candidate | 63,284 | 204 | 0 | `74461dbee7d777e5fe5bf6c34c9dd26812a2aafa6eac9882fba4fd78354b5d1c` |

A2J-A growth over frozen C2-A is 228 bytes. 63,284 is under 63,488. The inserted span in the A2J-A link listing is `0x60190b00..0x601a0234`. That listing's SHA-256 is `891ac926cfb0d1818ee80ab72aebf3fcfe797b22c9f824dd5638f19aab704993`.

Candidates A, B, and D were not linked, so this phase does not invent a size for them. Candidate D was rejected on pointer lifetime before a build. The 204-byte margin was not the reason a content hash was skipped. A later phase that does have a lifetime-safe check would still have to measure that check against this margin before adopting it.

The container is an emulator input. It was not packaged and it is not an install candidate.
