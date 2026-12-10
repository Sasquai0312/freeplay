# Persistent session ownership design

## Constraint

No general native deallocation → prefer **one** reusable Audio Lab session per boot.

## Lifecycle

`UNINITIALIZED → READY → ANALYZING → COMPLETE|CANCELLED|ERROR → READY`

Implemented experimentally in `a2d_session.c` (host/link research). `begin` re-inits rhythm state in place — **no cumulative allocations**.

## Strategies

| ID | Strategy | Verdict |
|---|---|---|
| A | `fw_operator_new` once (~104 B session + event buf) | **SUPPORTED as pattern**; capacity UNKNOWN |
| B | Genesis-owned workspace exclusive | **UNSUPPORTED** without exclusive-ownership proof |
| C | Extend existing native object | **UNKNOWN** — would require layout evidence |
| D | Other | none evidenced |

## Required sizes (see memory budget)

Session struct host: **104 B** (80 B rhythm + phase/counters). Plus caller event array and PCM chunk (stack or session-owned buffer).

## Storage of session pointer

Cannot grow `cfw_ram` (full). Candidate: field inside a future lab UI object also from `fw_operator_new`, or a dedicated small alloc whose pointer is held in that UI object — same pattern as `cfw_pages_genesis`.

## Failure

If `fw_operator_new` returns null → refuse enter (mirror Genesis). No retry storm.

## Do-nots

No CFW RAM growth; no sample-buffer scratch; no unverified free; no alloc-per-analyze.
