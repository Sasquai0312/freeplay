# Cancellation and failure contract

The sequence for a later file acquisition is:

Open → validate the header → read one bounded chunk → `alr_process` → repeat → after the declared data length, close → only then publish.

Nothing in this phase publishes. A failed or incomplete pass stays unpublished.

| Event | Reads | Handle | Buffer | Result |
|---|---|---|---|---|
| Cancel between reads | Stop. The in-flight `fw_file_read` is allowed to return. | Close after that return. | Reuse only after the return. | Discard. |
| Short read before the declared length | Stop. | Close. | Reuse after the return. | Discard. The 32-byte and 140-byte tails were valid only because they ended on the file size. |
| `fw_file_read` returns -1 | Stop. The `FIL` stays allocated. | Close, which freed it in the injected run. | Guards were intact. Reuse after the return. | Discard. |
| Invalid header | Stop before `alr_process`. | Close. | Unused payload. | Discard. |
| Premature EOF (`0` before the declared length) | Stop. | Close. | Reuse after the return. | Discard. A `0` after the declared length is the normal end. |
| Genesis exit or project transition | Stop as cancel. | Close after the in-flight read returns. | Same. | Discard. A project load was not run against a live handle. |
| Storage removal | Not reproduced. A `disk_read` error is the signal the wrapper already turns into -1. | Close after the read returns. | Same. | Discard. |

Closing is not a cancel. `fw_file_close` calls `f_close` and frees the `FIL`. It does not sit in the `disk_read` wait. On the emulator the read hook returns before `fw_file_read` returns, so close never overlaps a fill. On the stock path, close must wait until `fw_file_read` has returned, because the wait inside `disk_read` is still the owner of the buffer until then.

The injected failure was the emulator hook returning 4 for one sector. It is not a media error and not a removed card. It does show the wrapper's -1 return and that close, not the failed read, frees the 592-byte object.

`alr_cancel` still only affects the engine. The file close remains a separate call after the read returns.
