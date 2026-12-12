# P1A-R closeout: diagnostic safety closure

## A. Status and primary decisions

| Item | Value |
|---|---|
| Diagnostic decision | **`P1_DIAGNOSTIC_OFFLINE_PARTIAL`** |
| Packaging readiness | **`DIAGNOSTIC_PACKAGING_BLOCKED`** |
| Accept prior | `P1_DIAGNOSTIC_OFFLINE_PARTIAL`, A2I PARTIAL, P0 passed |
| P2 / device allocation | **BLOCKED** |

## B. Git provenance

| Ref | Value |
|---|---|
| Branch | `cursor/audio-lab-p1ar-diagnostic-safety` |
| Base P1A tip | `cf5d3b1827f489d1def066e000d2b0ba4a321247` |
| A2H | `48fcd380…` |
| A2I reference (not merged) | `2e400d50024f0291aa9afc13631dd3b2134d3c8f` |

## C. Frozen baseline results

| Check | Result |
|---|---|
| Host probe tests (P1A logic) | PASS |
| Host probe tests (P1A-R double-walk/cycle) | PASS |
| Linked F1a+probe (P1A reproduce) | **61 416 B** (matches P1A; sha prefix prior `82aaeb20…`) |
| P1A-R hardened probe link | **61 684 B** (+268 vs P1A; +844 vs F1a 60 840) |
| Margin above 2048 reserve | **+1 804 B** |
| Verifier tool | unchanged `30019d8d…`; builds used `--no-verify` + shred (unicorn hang known) |
| PPF retained | **none** (shredded) |

## D. Investigation results

1. **Toast redraw:** 12 virtuals pinned to display-manager methods; FLUSH can allocate via dirty type-7 → toast **rejected** for proven alloc-free diagnostic.
2. **Alternatives:** no verified nonallocating on-device field display established.
3. **Heap consistency:** signed size, bounds, Floyd cycle, double-walk; unstable → fail-closed. Not race-freedom.
4. **Firmware-backed UI activation:** **NOT_TESTED** end-to-end (no retained image; EVE toast path stubbed). Host + link evidence only.

## E. Implemented experimental changes

- `src/genesis_heap_probe.c/.h` — cycle + double-walk + clearer fail strings
- `tools/p1ar_build_linkonly.sh` — transient PPF shredded
- `tools/toast_redraw_resolve.py` — virtual pin evidence

## F. Tests / evidence scope

Host: `tests/test_heap_probe_host.py`. Static: toast resolve. No device. No flash.

## G. Resources

See §C. Stack: probe locals + Floyd pointers only. Heap: 0 from probe.

## H. Acceptance gates

See `ACCEPTANCE_GATE_MATRIX.md`.

## I. Remaining blockers

- Transitive zero-allocation display path
- Firmware-backed activation/dismissal under alloc instrumentation
- Allocator concurrency (inherited BLOCKED)
- Early warm-reset (inherited deployment blocker)

## J. Artifacts

Under `research/audio_lab_p1ar/` (sources, tools, reports). Build digests in local `/tmp/p1ar-out*` provenance (not committed flash images).

## K. Reproduction

```bash
python3 research/audio_lab_p1ar/tests/test_heap_probe_host.py
bash research/audio_lab_p1ar/tools/p1ar_build_linkonly.sh /tmp/p1ar-wt /tmp/p1ar-out
# confirms no_ppf_retained=1; measure ext_span from report
```

## L. Recommended owner action

Do **not** authorize diagnostic packaging or physical execution. Ranked next design (not implemented): Genesis on-panel `text_f` of the 32-byte probe string, avoiding toast FLUSH (`ALTERNATIVE_OUTPUT_PATHS.md`). Await separate authorization before any implementation or packaging.

## M. Hardware deployment status

Nothing packaged, flashed, or merged. P2 BLOCKED.
