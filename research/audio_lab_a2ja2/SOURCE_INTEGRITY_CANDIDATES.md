# Source integrity candidates

No candidate was linked. The A2J-A image stays the candidate. Margin if a later patch is built: 204 bytes under the 63,488 ceiling. Reserve 2,048. `verify.py` unchanged.

## A. Verified native revision or generation identity

Not available. The audit found no sample counter, pool counter, or project generation id. `PROJ_NAME` is a string, not a generation. Using the vector word at entry `+0x08` would be an undocumented value from one fixture. Coverage of PCM, ABA, and project load would be zero until such an id existed. No RAM, no allocation, no footprint, because there is nothing to call.

## B. Verified native mutation notification

Not available. `fw_import_files` and `fw_undo_push` do not call Genesis. Import changes the pool only as a side effect of the stock load. Undo groups sequencer edits. There is no destructive-edit notification. A listener that does not exist cannot invalidate anything. No hook was added.

## C. Identity plus the A2J-A lifecycle invalidation

This is the current firmware. Leave retires `GA_DONE` and drops the preview. Generate re-checks the tuple, slot, length, sensitivity, and tempo formula. Project load is uncovered when it skips the leave tick. ABA and in-place PCM are uncovered because the tuple does not move. Pointers are safe only while `same_source` still sees those pointers in the slot. Execution cost is the A2J-A check already measured (228 bytes over frozen C2-A, margin 204 remaining). No further RAM. No allocation. Concurrency of the pool during the check is not proved. Workflow: a new visit analyzes again; a same-visit bound analysis can still be consumed; Apply still writes after a silent PCM edit.

## D. Bounded source-content verification

Rejected before a build. A partial fingerprint does not detect an arbitrary edit. A full scan of the channel buffer is an unbounded read on the UI thread, and it dereferences the channel pointer. That pointer is verified only by `same_source` seeing the same address still stored in the slot. It is not verified against free, remap, or an audio-IRQ reader. Concurrent mutation during the scan is not established, so the scan would not be an atomic snapshot. No size was linked, because the candidate fails the lifetime rule before the capacity rule.

## E. A tighter workflow that refuses unsafe reuse

The only workflow that avoids a PCM read is to drop every preview at the moment it is built unless Apply happens in the same gesture, or to refuse Audio Apply entirely. That would break the legitimate Generate-then-Apply path (SI12) without detecting the edit. It also would not make a project switch safe if the view stays open and a new analysis then reads a freed pool. Not implemented. Usability cost would be: no held preview.

## Why nothing new was compiled

A, B, and D have no safe verified mechanism. E changes the product without closing project lifetime. C is already shipped in A2J-A and still leaves PCM, ABA, and untested project loads open. Adding code for a check that cannot see those cases would spend the 204-byte margin without a source-integrity proof. The capacity gate was not the reason for rejection. A future content check that did meet the lifetime rule would still have to be measured against the 204-byte margin before it could be adopted, and it would need its own capacity-recovery phase if it did not fit.
