# Storage and lifetime assessment

**Decision [I15–I20].** The hybrid design reduces the volume and duration of file exposure compared with repeated PCM reads. Existing evidence supports the application lifetime on returning calls. Physical completion, coherent handoff, error termination and filesystem consistency remain independently open.

## Acquisition contract [S16, S17, C14, N08]

The device consumes a host-produced snapshot. A fresh load retires the old grid first. It checks request bounds, zeroes the 112-byte stack wrapper, checks FIL capacity and opens /AudioLab/source.gar read-only. On the complete path the body read must return 80, the one-byte probe must return zero, and close must return one. A short first read short-circuits the second. Close precedes record validation and identity matching.

GAR1 requires magic 0x31524147, version 1, length 1–64, sensitivity 0–100, zero flags, tempo 200–4000 tenths, 64 velocities no higher than 127, a zero unused tail and FNV-1a over the first 76 bytes. Publication also requires exact requested length, sensitivity and tempo. The checksum does not authenticate a producer, freeze contents or prove musical intent. A compatible snapshot can be reused during a visit without reopening even after root or gate edits. The sample selector does not initiate on-device PCM analysis.

## Whose memory is at risk?

| Layer | Observed or inferred ownership | Lifetime boundary |
|---|---|---|
| Application record and extra byte | H3-01 logical pointers 0x2005f43c and 0x2005f43b [C17] | Live in call frame through close and checking. Neither was the observed disk target. |
| FIL sector | 0x2004e358, exactly 0x50 after FIL 0x2004e308 [C17] | A 512-byte window inside the 592-byte payload. A returning close can free the object, including on the measured close failure. |
| Filesystem window | 0x200062c0 in the metadata trace [C17] | Survives application return but may be reused by another operation. |
| Card bounce | Stock card-owned aligned buffer, with copy-back on the selected path [S15, S18] | Longer lifetime does not exclude a collision with a later transfer. |
| Physical destination | Actual controller selection unavailable [U18, U19] | Requires evidence of last controller access before reuse, not merely CPU return. |

The H3 addresses illustrate one matched historical fixture. Stock selection uses the disk buffer's four-byte alignment and a clear card flag at +0x25 for direct use. Otherwise it selects the aligned bounce path. The unaligned trailing byte cannot decide that branch. F0A's larger WAV reads sometimes exposed a caller buffer directly. GAR1 removes the 1,024-byte streaming buffer and repeated chunk processing. Two logical reads on the normal path need not mean two disk operations. Both designs still use the same FIL allocation, FatFs and controller [C15, S17, I18].

## What a return establishes

- **Success [S15, S19].** Stock disk_read at 0x600bbcd0 leads to card transfer 0x600c04c4 and host wait path 0x600c0f14. The consumer at 0x600c0b94 uses host+0x6c with mask 0xf and possibly 0xc. Static success requires the wait and relevant status checks. The producer remains unidentified. A status indication alone does not prove a final DMA beat has retired.
- **Cache [S18, U18].** Host +0x84 conditionally selects clean before transfer and invalidate after the wait, in 32-byte lines. Memory reachability, active cache attributes, actual path, range rounding and adjacent dirty data remain unmeasured. Four-byte alignment cannot establish line ownership.
- **Failure [C19, C14, U19].** Truncation, trailing bytes, missing file, injected disk failure and a returning second close failure suppressed publication. Timeout argument 0x7d0 has no established wall-time unit here. The 0x37de failure path was unavailable under the hook. A failure return alone cannot exclude a pending write after close. The emulator fills memory at disk_read and bypasses the physical controller entirely.
- **Media and writers [U20, H20].** A missing file differs from media loss during a transfer. Card/host locks do not prove stable mount, handle or content throughout the read pair. Replacement between reads, cache inconsistency and a complete but unintended matching export are different hazards. No torn-content acceptance or physical late write was observed.

S01–S08 require distinct evidence. Read-only access limits direct file modification, yet a late store could affect a reused heap object and a wrong grid can reach project data through later Apply. The S09 application-level mitigation applies only after a return. No forced faults or media removal form part of this assessment.
