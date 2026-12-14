# Post-reset functional results

## After cold start (HG1, HG12)

| Check | Result |
|---|---|
| Genesis opens | Yes |
| Audio Lab responsive | Yes |
| Old preview eligible | No on fresh enter (`valid` 0 until Generate) |
| Fresh Generate | Yes; seven hits; hash `882377695` |
| Apply destination | New preview hash after Generate |
| Seven Genesis labs on menu | Yes (Melody through the Audio Lab entry path used here) |
| Unexpected free of session | None observed; session retained across leave |

## After detected synthetic warm reset (HG2, HG11)

No live Genesis Lab was attached inside the same process after the check. Continued boot allocated a fresh `pages` object. A subsequent **new** Lab process (HG12) opened Genesis and generated successfully. That is cold-start recovery after characterization, not in-process warm-reset recovery UI.

## After early-miss synthetic warm reset

No in-process Lab was driven after the miss. The functional claim is limited to the ownership break: allocator rebuilt, owners not cleared by the check. Claiming a full UI recovery path after authentic warm reset remains out of reach without an authentic reset model.

## Incomplete acquisition (file open/read/close)

Hybrid acquisition is synchronous inside `genesis_audio_load`. The emulator cannot interrupt those calls with an authentic reset. Reset during session allocation, FIL open, record read, close, or snapshot publication is **NOT_TESTED**. Success after acquisition is not evidence for mid-acquisition reset. Physical DMA and storage-completion blockers stay open.
