# Seed navigation

## Owner report

Scrolling a seed through tens of thousands of values in steps of one is too slow. The request is UX-04. It applies to all seven Genesis labs.

## What the firmware already does

The encoder reaches Genesis as input kind 4. The value is the signed detent delta from `cfw_in_encoder`. On `0.2g`, config-state handling kept only the sign, so every detent changed the selected parameter by 1.

The stock accelerator is `cfw_encoder_shift` in `pages.c`. It multiplies the delta by a constant: 5 on menus, or the page's own multiplier. Genesis already uses Shift+encoder to move between parameters. Reusing that multiplier would change parameter navigation. No separate velocity API was found. The correction does not call `cfw_encoder_shift`.

## Interaction

Acceleration is computed only when the selected parameter is Seed, Shift is not held, and the screen is the config state. Every other parameter still changes by one step in the detent's direction. Shift+encoder still calls `next_param` by sign. Generate and Regenerate are the same controls as before.

The step comes from `fw_millis` and the previous Seed event:

| Condition | Step |
|---|---|
| First Seed event, a direction change, or a gap of 300 ms or more | 1 |
| Same direction, gap under 180 ms | 10 |
| Same direction, gap under 100 ms | 100 |
| Same direction, gap under 45 ms | 1000 |

If one event already carries a magnitude larger than that time step, the magnitude is used, up to 1000. Leaving Seed, or using Shift+encoder, clears the timer, so the next Seed edit starts at 1.

These gaps were checked in the emulator by spacing `turn` calls. A 30 ms gap stepped by 1000, a 70 ms gap by 100, a 140 ms gap by 10, and a 400 ms gap by 1. The thresholds are the ones that matched those measured gaps. They are not a hardware detent capture.

## Safety

The seed remains a `u16` in the range 0 through 65535. The step is added in 32-bit arithmetic and then clamped. A step at either end stays on that end. The value 0 is still stored. Generate continues to treat a stored 0 as seed 1, which is the existing rule.

A Seed change calls the existing `invalidate` path. That drops the preview and a pending Markov learn. It does not write native pattern data, does not advance the committed Turing register, and does not publish a Markov model. No new random generator was added. Regenerate still mixes the displayed seed with `fw_millis`.

Changing the seed does not change Phrase, Root, or any other parameter. The UI object grew from 3,200 to 3,208 bytes so it can hold the previous event time and direction. That storage is the heap object. Static CFW RAM stays 256 of 256. `cid` stays at offset 3134.

## Linked size

| Section | Bytes |
|---|---|
| `seed_step` | 128 |
| `next_param` growth, clearing the timer | 8 |
| Encoder handler plus `adjust`, net of the split that pulled `adjust` out of the handler | 48 |

The 48 bytes also contain the two comparisons that switch Src to Custom when Root or Scale is turned. Attributed seed cost of the dedicated function is 128 bytes. Combined with the scale correction's 583 bytes, the named sections account for most of the 872-byte extension growth. The remainder is the `Native`, `Custom`, and `Scale mismatch` strings, the parameter-name entry, and alignment between sections.

Production extension: 61,276 of 65,536. Free 4,260. The 2,048-byte reserve remains, leaving a 2,212-byte feature budget. The diagnostic extension grew by the same 872 bytes, to 62,108, with 3,428 free. The cave remains 15,910 of 16,384.

## Emulator results

`research/g6d/diagnostics/g6d_scale_seed.py` passed 44/44 on the production image and 44/44 on the diagnostic image. The production run included:

- One slow step on Melody, Euclid, Arp, Turing, Markov, Mutate, and Chords.
- Fast positive and fast negative steps of 1000, after a single priming step.
- A direction change steps by 1.
- A 400 ms pause returns the step to 1.
- Gaps of 140 ms and 70 ms step by 10 and 100.
- The value stops at 65535 and at 0.
- Two quick turns of Density change it by 2.
- Shift+encoder moves off Seed and leaves the seed value in place.
- Generate from seed 101 produced the same first note twice. Regenerate changed the seed and previewed.
- The native step and the first 128 bytes of the evolution object were unchanged by the seed edits.
- After an accelerated Seed change on the Chord lab, Generate previewed and left the project bytes unchanged.
- A recovery flag survived a Seed edit. Apply still showed `Recovery required`.

Portable Genesis tests passed on the host. Clang's address sanitizer runtime is not installed here, so that host build was not run. `cfw/tests/test_tools.py` needs the Play 1.6.0 image, which is not in this tree, so that file was not run.

The production preflight opened Genesis, generated, cancelled, and closed through 100 cycles, and the UI allocation was the single 3,208-byte object. Its edit-lock sample once observed the stock editor's counter at 1. Samples 20 ms later on both `0.2h` and `0.2g` were 0. The counter is held across one stock call. It was not left held.

## Owner retest

On `1.3.0-FreePlay0.2h`, in each lab you use:

1. Select Seed. Turn slowly. Each detent should change the seed by 1, in either direction.
2. Turn faster. The seed should move by tens, then hundreds, then thousands. Stop, wait briefly, and the next detent should be 1 again. Reverse direction and the first detent of the new direction should be 1.
3. Run the value into 0 and into 65535. It should stop there.
4. Select Phrase, Root, or another parameter and turn quickly. It should still move by 1.
5. Hold Shift and turn. The parameter should change. The seed should not.
6. Stop on a seed, Generate, and Apply only if the preview is the one you want. Generate again from that same seed. The preview should match. Regenerate should move to a different seed.
7. Changing the seed should not write the pattern. Notes already on the track should stay until Apply.
