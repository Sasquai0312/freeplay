# Emulator fidelity audit

The historical suite is `research/audio_lab_p1asr/tools/p1asr_activation_vdev.py`. This phase did not edit it. Its previous results stay where they were. On the corrected image it still reports 14/14, and that count still does not include a reopen.

## What the 14 checks do

The script boots the image, arms an external MIDI track, opens the menu, and enters Genesis with `flows.enter_item(MENU_GENESIS)`.

| Step | What the harness does | What it asserts |
|---|---|---|
| Genesis entry | Menu open, then item 4 | Object found, `wmode == 7`, `ST_CFG`, `diag_valid == 0` |
| Shift+Top | Shift held, Top tapped, then 120 ms | `diag_valid == 1`, magic, status, fit bit, an EVE text line |
| Repeat capture | Shift+Top again | `diag_valid` stays 1, magic stays |
| Top without Shift | One Top tap | The check expression is `lab changed or True`, so the check passes either way |
| Back | `BTN_BACK` (id 7), and a second Back if `wmode` is still 7 | `wmode != 7` |

`diag_valid == 0` is asserted only before the first Shift+Top, on a freshly allocated object. The script never writes `diag_valid` or the probe fields. It does not free the `genesis_ui` object and does not call `state()` itself. Back is the same button id the firmware treats as stock leave on `ST_CFG`.

## What the 14 checks skip

After `wmode` leaves 7 the script stops. It does not open Genesis again. It does not read `diag_valid` after Back. It does not assert that the heap line is absent on the next open.

That matches the frozen-image trace: Back does set `wmode` to 0, the widget is gone, and the display log has no heap line while the view is closed. The object still holds `diag_valid == 1` and `n17 f57048 L54108Y`. The next open paints that line. The suite's last check is true on the frozen image and was true in the historical 14/14 runs. The hardware failure is the next open.

## Candidates that were checked

| Candidate | Finding |
|---|---|
| Harness reset diagnostic state directly | It does not. The only `diag_valid == 0` check is the initial read of a new object. |
| Harness recreated the UI object | It does not. The firmware allocates the object once. The repro sees one address across leave and reopen. |
| Harness reinitialized Genesis between leave and a second entry | There is no second entry. |
| Harness bypassed native navigation | Back is button 7. On `ST_CFG` the firmware returns 0 and `view_close` runs. |
| Harness used a different Back path | Same button, same stock-leave return. |
| Harness failed to preserve state between entry and exit | State is preserved. The suite never looks at it after exit. |

The Top-without-Shift check is true even when the lab index does not change. That is a property of the existing expression. It is not the reason the stale line was missed. The missed assertion is the reopen.

## Display while Genesis is closed

On the frozen image, after Back, `wmode` is 0, `lit` is 0, and the EVE log for that window has no heap line. The arm is still set. The owner's report says the line remained visible after closing and reopening Genesis, and marks both dismissal and line clearance FAIL. The reopen paint is reproduced. A heap line that stayed on a non-Genesis screen was not present in the emulator log, because `view_close` destroys the widget. The procedure's required check is the next open, and that check fails offline on the frozen image the same way it failed on the device.
