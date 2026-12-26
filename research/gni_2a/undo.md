# Native undo investigation

The all-off undo result from GNI-1 reproduces on unmodified FreePlay 1.0.2 and on stock Polyend Play+ 1.3.0. Euclidean shows the same result. It does not add a separate undo failure. Stock undo was not modified.

Offline virtual Play+ only. Logs are in `logs/undo_baseline.txt`, `logs/undo_stock.txt`, and `logs/undo_candidate.txt`. The probe is `logs/undo_probe.py`.

## What was compared

Each step record is the set of on steps, plus the stored note of every step. The boot pattern has every step off and every note absent.

## Normal undo still works

On unmodified FreePlay 1.0.2, Scale Run turned every step on. Bassline then wrote steps 0, 4, 8, and 12. Shift+Back restored Scale Run, including the Scale Run notes.

On the GNI-1 candidate, the same Scale Run and Bassline pair undid in the same way. One Euclidean apply of 5 pulses wrote steps 3, 6, 9, 12, and 15. Shift+Back restored the boot pattern.

On stock firmware, Random+ wrote steps 0, 4, 8, and 12. Stock Euclidean then left only step 0 on. Shift+Back restored the Random+ steps and notes.

## All-off case

On unmodified FreePlay 1.0.2, Scale Run wrote notes on every step. Turning every step off with the pads left those notes stored and every step off. Bassline then wrote its four steps. Shift+Back restored the boot pattern: every step off and every note absent. The pad-cleared pattern, with its stored notes, did not return.

The GNI-1 candidate produced the same pad-clear result.

On the candidate, Euclidean 5 followed by Euclidean 0 left every step off and kept note 60 on the five steps that had been on. A later Euclidean 5, then Shift+Back, restored the boot pattern. The zero-pulse pattern did not return.

On stock firmware, Random+ followed by pad clears left every step off and kept the Random+ notes. The following stock Euclidean apply did not change that pattern on this virtual card. One Shift+Back then restored the boot pattern, with the notes absent. The pad-cleared pattern did not return. That stock step is weaker than the FreePlay case, because the following fill did not rewrite the steps. It still shows that the retained-note all-off pattern is not what undo restored.

## Origin

The result is present on stock firmware and on unmodified FreePlay 1.0.2. FreePlay Fill integration did not create it. The virtual device shows the same result that GNI-1 recorded, including the retained notes that distinguish an all-off pattern from the boot pattern.

Euclidean uses the same stock undo path around `cfw_fill_apply`. Its all-off result matches the pad-clear result on unmodified FreePlay. No Euclidean-only undo regression was measured.

## Mitigation

No correction is proposed for this phase. A later undo change would be a stock behavior change and needs separate authorization.

Until then, a generator that can turn every target step off should treat undo after that all-off pattern as returning to the earlier boot-like pattern, not as restoring the all-off pattern. Preview and cancellation should not rely on that all-off pattern remaining on the undo stack.
