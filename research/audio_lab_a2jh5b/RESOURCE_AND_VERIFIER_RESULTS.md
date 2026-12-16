# Frozen H4 resource and verification record

Both before Mod execution and at closeout the PPF hashed to `6042e06212d80a15fea20c40223542da7511d856307c3ed6e85b68cfb99c5524`. The link map retained SHA-256 `be38f47876698d50fe6a4bf06d80b8c0323268d10fa58a7c5ccc5921cee2fb9e`. No alternative optimization, retention or link policy was used.

| Budget or check | Result | Evidence |
|---|---:|---|
| Extension | 62,856 B | Rebuilt range 0x60190b00 to 0x601a0088, exclusive end |
| Maximum and usable margin | 63,488 B and 632 B | Existing limit minus measured span |
| Protected reserve | 2,048 B | Remains excluded from the maximum |
| Cave | 15,930 B used, 454 B free | rt1062.bin length and rebuilt cave extent, 16,384 B total |
| CFW RAM | 256 B | 0x20002700 to 0x20002800, exclusive end |
| Audio session | 84 B request, 92 B chunk | Inherited on identical firmware |
| FIL | 592 B request, 600 B chunk | Inherited on identical firmware |
| Unexpected stock differences | 0 | Rebuilt PPF report and production verifier |
| TBB / TBH | 0 / 0 | Merged object scan with H2A method, also Cortex-M7 llvm-objdump |

The extension and cave are separate. The traced Mod heap request of 920 B is separate from the Audio session and FIL.

## Actual verification

The production build returned 0. Its unmodified cfw/tools/build.py at line 285 invoked verify.verify_build on the rebuilt H4 PPF. All 96,932 record checksums validated. Of the stock records, 1,018 changed and 3,929 additional records were inserted. The verifier decoded 417 functions, resolved branches and addresses, checked hooks and reported PASS. The bundled emu_slice run reported 43/43 passed. This is an actual rerun required by the rebuild, counted once. It does not add 43 gates to the matrix.

The H4 wrapper then invoked verify.py again. The connection dropped during that duplicate run. The process ended without a recorded standalone result and verify.log was empty. No second PASS is claimed. The standalone entry calls the same verify_build function as the completed invocation. In this version report_imgs is an unused formal parameter. The successful build output, 43 individual results, and independently rechecked image hash are the evidence used here. No verification step was modified.

See build.log, build_excerpt.md, emu_slice.log, linked.txt and final_checks.log. The handwritten phase history and the H5A inherited verifier result were not counted as new tests.
