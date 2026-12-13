# Revised deployment roadmap

No phase below is authorized by this document. P2 stays blocked. A2J-B does not start.

## 1. Owner review of the snapshot contract

- Objective: choose whether a finished `vel[]` is a transcription that may outlive the sample bytes, or a live binding the program cannot enforce.
- Prerequisites: this audit.
- Deliverable: a written choice, including whether the snapshot dies on Genesis leave.
- Implementation: none.
- Gates: the choice names B, or it names A and accepts that byte edits stay undetected until a mechanism exists.
- Still blocked after it: acquisition during `GA_RUN`, reset, allocator residual, hardware.
- Capacity recovery first: no.

This phase is first because it deletes or keeps the post-completion identity edge. The later research has a different scope under each choice.

## 2a. If B is accepted: acquisition-window research

- Objective: determine whether the pool entry and the SDRAM frames stay mapped, and whether any native store hits them, from `begin` through the last chunk of one `GA_RUN`.
- Prerequisites: the owner choice, and the rule that `ch0` is not loaded to test a project id.
- Deliverable: a trace or a static proof for the voice and for `fw_import_files` / Delete Unused during an active analysis. Project load during `GA_RUN` stays in scope.
- Implementation: still none until that evidence says the window holds.
- Gates: every chunk’s source is either stable or the run ends in `GA_ERR_CHANGED` before a load of a freed buffer. Unknown writers stay unknown.
- Still blocked: reset, IRQ allocation claim, hardware, a project load that has not been traced.
- Capacity recovery first: no, unless the later patch measures over 204.

## 2b. If B is rejected: stop on content identity

- Objective: do not invent a fingerprint.
- Prerequisites: the rejection.
- Deliverable: the deployment remains blocked on SI2–SI4.
- Implementation: none.
- A native revision search is not the next action. A2J-A2 already closed the CFW surface that was available.
- Capacity recovery first: no.

## 3. Reset acceptance, in parallel after the contract

- Objective: either bound the early warm reset or accept it in writing beside the existing millis-wrap disclosure.
- Prerequisites: none from phase 2. It blocks trusting the session across reboot for A and for B.
- Deliverable: a reset note with the earliest safe publish point, which this audit places after a clearing `cfw_ram_check`.
- Implementation: none in this recommendation. A2H already rejected the corrections that needed unverified boot timing.
- Capacity recovery first: no.

## 4. Allocator residual, still not merged with PCM work

- Objective: pin vectors 116, 128, and 129, or record an owner acceptance that the stock lock is empty.
- Prerequisites: none from the snapshot choice. Do not treat a PCM result as a malloc result.
- Implementation: no allocator patch and no interrupt mask.
- Capacity recovery first: no.

## 5. Authorized implementation, only after 2a or an explicit acceptance of 2b’s hole

- Objective: the chosen contract, destination checks unchanged, no new malloc, reserve held.
- Prerequisites: the owner text, the acquisition result that the contract needs, and a measured link.
- Deliverable: a new image, separate suites, no combined totals.
- Capacity recovery: only if that link exceeds 63,488. It is its own phase. It is not bundled into the contract change.

## 6. Hardware

Stays behind the contract, the acquisition window for that contract, and a written position on reset and the allocator residual. The diagnostic heap fit does not open it. P2 stays a separate authorization.

Phases 3 and 4 can proceed beside 2a because their edges do not feed the snapshot decision. They should not be merged into 2a. The questions are different objects in different memories.
