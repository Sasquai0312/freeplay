# Cancellation and failure contract

No partial or failed pass becomes a snapshot. The current publisher already treats `GA_DONE` as the only success phase. A file reader adds a handle and a byte cursor beside that rule. This contract is specified, not implemented.

## Stop reading

Further reads stop immediately on:

- user cancel
- Genesis exit
- a project transition or any other main-thread file operation that acquisition cannot exclude
- `fw_file_open` returning 0
- `fw_file_read` returning -1
- a short read before the accepted data length
- an envelope rejection
- a change in the data length recorded at open

`alr_cancel` makes the next `alr_process` return `ALR_ERR_CANCELLED` and emit nothing. The host run confirmed that. It does not close a file. The file close is a separate step.

## Outstanding reads

The verified wrapper does not return until `f_read` returns, and `f_read` has no cancel. Close is called only after the read that is already in progress has returned. `fw_file_close` frees the `0x250` heap object. It was not shown to cancel a transfer. Assuming that it does would be wrong on any hardware path that completes after the call.

## After the stop

| Step | When |
|---|---|
| Reads | No further `fw_file_read` after the failing call returns. |
| Handle | `fw_file_close` after that return, including on open failure if open left an object. Close treats FatFs result 9 as success. |
| Buffers | The chunk buffer may be reused after the read returns. It holds no snapshot. |
| Partial events | Discarded. `prev.valid` stays clear. Velocities already written during the pass are not a result. |
| Snapshot | Published only after the accepted data length has been consumed, the engine returned `ALR_OK` for every chunk, and the handle has been closed. |

Reset and exit take the same path as cancel: stop, finish the in-flight read, close, discard. A reset that re-enters the allocator is still the separate session-allocation problem. This contract does not free the session.

File replacement and card removal are detected only as a short read, a read error, or a length mismatch. There is no separate removal callback.
