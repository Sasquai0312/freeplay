# Acceptance gates

Observed rows are emulator results on stock firmware. They are not Audio Lab acceptance and not hardware acceptance.

| Gate | Result | Why |
|---|---|---|
| SOB1 Baseline and allocator provenance | PASS | Addresses match A2J-S0A. Reset, bump, and the cursor invariant were executed. Image `74461dbe…` was not rebuilt. |
| SOB2 Instrumentation coverage | PASS | CPU store, host write, negative call, and the real alloc/reset functions were tested on a scratch arena. Sample DMA is unmodeled and is stated as such. |
| SOB3 Native allocation | PASS | Boot: 1 reset, 58 thread allocations, 0 backward cursor stores. The sample pointer is the base of the last allocation. |
| SOB4 Delete and replacement | PARTIAL | Delete Unused ran and left slot 0. A second import added pool entries and did not call the bump. Those entries' pointers were not read. |
| SOB5 Reset and reuse | PARTIAL | After the boot reset, no reset and no rewind. Reuse inside the 28 MB allocation is possible and not mapped per import. |
| SOB6 PCM mutation coverage | PARTIAL | Import writes are CPU byte copies plus host SD reads. Playback of this span did not change the checksum. Other editors were not run. |
| SOB7 Native voice behavior | PARTIAL | The audio callback ran and the span was stable. `instrument + 0xd8` was not resolved. Audition was not run. |
| SOB8 Acquisition lifetime | PARTIAL | The cursor was stable for every post-boot scenario that ran. `GA_RUN` did not run. |
| SOB9 Acquisition content consistency | PARTIAL | Stable for stock playback of this span. Not measured across analysis. Import is a writer when it runs. |
| SOB10 Cancellation access ordering | NOT_TESTED | SI10 was not repeated. The session image is absent. |
| SOB11 Project lifecycle | PARTIAL | Open Project lists `/Beta` and then asks to save. The load did not run. The cursor did not move while the prompt was up. |
| SOB12 Enforceable strategy | PARTIAL | No outcome A or B envelope is established. |
| SOB13 Resources | PASS | Estimates are separate from the measured 63,284 / 204 / 2,048 / 1,256 / 1,264 figures. |
| SOB14 Frozen baselines | PASS | Research files only. Historical suite totals were not re-run and were not regraded. |
| SOB15 Deployment blockers | PASS | Listed in `NEXT_PHASE_RECOMMENDATION.md`. |

A deployment safety claim is not available. SOB8, SOB9, SOB10, and SOB11 are not established for the Audio Lab interval.
