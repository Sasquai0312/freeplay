# C3-R2 WAV format resource comparison

Three reader layouts were linked on the same subtraction base (R4, span 63,128). None is adopted. A restricted format can simplify a later product only after owner review, and every layout below rejects a malformed file instead of treating it as PCM.

The reader has no seek. A second `data` chunk cannot be detected without consuming the first. Every layout therefore rejects a second `fmt` when it can see one, and it stops at the first accepted `data` chunk. A file whose real audio is a later chunk is rejected by the restricted layouts and is not silently decoded from the wrong chunk by the general walk: the general walk accepts the first well-formed `data` chunk after a valid `fmt`.

Linked cost is the full extension span. The difference versus R5 is the format's own effect.

| Layout | Candidate | Span | Versus R5 | Versus the 63,488 ceiling |
|---|---|---:|---:|---:|
| A. Bounded sequential RIFF walk | R5 | 63,912 | 0 | 424 over |
| B. Restricted PCM16 envelope | R7b | 63,892 | −20 | 404 over |
| C. Canonical 44-byte PCM16 | R7 | 63,744 | −168 | 256 over |

## A. General sequential walk

Supported: RIFF/WAVE, one `fmt` chunk of 16 to 256 bytes, PCM tag 1, 1 or 2 channels, 16-bit, rate 8,000 through 96,000, matching block alignment and byte rate, then a `data` chunk whose size is a positive multiple of the block and at most 10,000,000 frames. Up to 32 chunks. Unknown chunks are skipped when their padded size fits in the remaining RIFF bytes. `fmt` may follow other chunks. `data` before `fmt` is rejected.

Unsupported: non-PCM, float, more than two channels, rates outside the range, a second `fmt`, more than 32 chunks, a chunk that does not fit, a truncated read.

Validation: the checks above, plus RIFF size in 4 through 16 MiB, odd-size padding included in the remaining-byte check, and a read count that must match the request.

Malformed input: short reads, overlong reads, bad tags, inconsistent block or byte rate, data that is not a whole number of frames, and a chunk that would walk past the RIFF end all return failure. The session phase becomes `GA_ERR_READ`. Nothing is published.

Workflow: a user file may contain `LIST`, `fact`, `JUNK`, or a `fmt` that is not the first chunk, within the caps. The product would still require PCM16 mono or stereo inside the rate and size caps.

Linked cost: 63,912. This is the layout used for the net-capacity decision's general case.

## B. Restricted envelope

Supported: the first chunk is `fmt` with size 16 through 40, the second chunk is `data`, and the PCM field checks from layout A pass. No other chunks are accepted.

Unsupported: any leading or intervening chunk, a `fmt` larger than 40 bytes, extra metadata after `data` is not read because the model stops at the first data chunk. A file that is not exactly `fmt` then `data` fails.

Validation: same PCM field, size, and arithmetic checks as layout A, plus the order constraint.

Malformed input: a `JUNK` chunk before `fmt`, a `fact` chunk between `fmt` and `data`, a truncated header, and a data size that is not a whole number of frames all fail closed.

Workflow: exports that write a `fact` or `LIST` chunk before `data` would need a rewrite. Many PCM16 exports that are already `fmt` then `data` with a 16-byte `fmt` would pass. A 18-byte `fmt` with a zero extension word would pass the size window and still has to satisfy the PCM field checks.

Linked cost: 63,892, which is 20 bytes under the general walk and 404 bytes over the ceiling.

## C. Canonical layout

Supported: a 44-byte header. `RIFF` size covers the header and the data. `WAVE`. `fmt ` size exactly 16. PCM fields as in layout A. `data` begins immediately. Data size is a positive multiple of the block, within the frame cap, and within the RIFF size.

Unsupported: any extra `fmt` byte, any chunk before `data`, any chunk between `fmt` and `data`, and any file that is not this exact organization.

Validation: one 44-byte read, then the field checks, then bounded data reads of at most 1,024 bytes into the existing session buffer. There is no skip loop.

Malformed input: a header shorter than 44 bytes, a `fmt` size other than 16, a tag other than `data` in the second chunk slot, a data size that disagrees with the RIFF size, and a partial frame all fail. The model does not reinterpret the bytes as audio.

Workflow: the user, or a later tool, would have to produce this exact layout. Files with a fact chunk, a list chunk, or a 18-byte `fmt` would be rejected until rewritten. That is a product restriction and is not adopted here.

Linked cost: 63,744, which is 168 bytes under the general walk and 256 bytes over the ceiling. It is the smallest linked replacement in this phase.

## Shared bounds

| Bound | Value |
|---|---|
| RIFF size | 4 through 16 MiB (`0x01000000`) |
| Frame cap | 10,000,000 frames |
| Channels | 1 or 2 |
| Bits | 16 |
| Rate | 8,000 through 96,000 |
| Pull size | at most 1,024 bytes, into the existing session buffer |
| Chunk cap (layout A) | 32 |
| Extra fmt bytes (layout A) | at most 256 |
| Path constant | `/AudioLab/source.wav`, 21 bytes of read-only data |

Arithmetic uses explicit remaining-size checks before a chunk size is added to the cursor. A padded odd size that would wrap the remaining count fails.

## Adoption

No layout is selected. The canonical layout is the cheapest and still does not fit. Choosing it would also reject ordinary WAV files that contain metadata chunks. That product decision belongs to the owner.
