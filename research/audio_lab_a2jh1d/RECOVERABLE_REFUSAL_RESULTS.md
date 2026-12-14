# Recoverable refusal

The returning refusals were recovered in the same emulator session. The emulator was not restarted between the refusal and the next successful Generate.

HD3 and HD8 left the UI in `ST_ERR` with an invalid preview. The injection was then disarmed, the tempo was set back to 120, and the 64-step record was restored. HD7 opened the file once, allocated and freed one 592-byte FIL, and published a valid 7-event preview. The following Apply wrote those 7 steps. Destination hash after the preview was `882377695`. Recovery stayed 0.

HD10, HD11, and HD12 are failures after a preflight that returned 1. Each opened the file, allocated one FIL, and freed it. The preview was retired and the text was "No record". HD10 removed the record. HD11 injected a failed read. HD12 injected a failed close. None of these is a rejected preflight. After HD12, HD7b acquired the record again in the same session: phase `DONE`, preview valid, 7 events, one open, one allocation, one free.

Apply after HD3 and after HD4 did not write. Confirmation could not be accepted because `confirm_replace` was already 0 and the preview was invalid.
