# Virtual device and Unicorn fidelity boundaries (A2E-R)

The virtual Play+ (`cfw/vdev`) boots the **authentic** stock 1.3.0 + G6D image in Unicorn 2.1.4.
Its CPU is Unicorn's ARMv8 AArch32 core in Thumb state with VFP enabled, because Unicorn's
Cortex-M mode cannot map the system control space. M-profile behaviour is modelled around that
core. This file fixes what each A2E result can and cannot claim. Each boundary was established
by reading `cfw/vdev/{vplay,hle,boot,stage,session,flows,periph,sdcard}.py` before any results
were interpreted.

## Classification

| Layer | Class | Notes |
|---|---|---|
| Stock firmware instructions (UI, menus, sample browser, importer `fw_import_files`, pool, FatFs, main loop) | **Authentic firmware** | Executed instruction by instruction from the verified image |
| G6D CFW code (cave + extension, `cfw_app_update`, Genesis) | **Authentic CFW** | From the byte-identical G6D image |
| `fw_operator_new` → `operator new` → newlib-nano `malloc` → `_sbrk` | **Authentic firmware** | Not hooked or replaced. A2E only adds an observe-only entry hook that logs size and caller. |
| Heap contents at a given moment | **Authentic code, emulated history** | Shaped by the emulated boot. USB and other unmodelled peripherals may take different allocation paths than on hardware (see below). |
| CPU core | **Modelled** | A-profile core. MSR/MRS of PRIMASK/MSP/PSP/BASEPRI are emulated, exception entry and exit happen in Python, and there is no cycle accuracy. |
| Time | **Modelled** | One SysTick per 100000 instructions. DWT CYCCNT is scaled. Emulated milliseconds are not device milliseconds. |
| SD card | **Host substitute at sector level** | `disk_initialize/status/read/write` are high-level-emulation hooks onto a host FAT image (`hle.install_sd`). Everything above the sector driver, including FatFs, WAV parsing and the importer, is authentic. |
| USB device task / USB MIDI transmit | **Stubbed** | `usb_task` returns 0. MIDI TX is skipped while the device handle is 0. |
| Pad-LED eDMA | **Stubbed** | Transfers complete immediately |
| Audio DMA / codec | **Not modelled** | `enable_audio` is opt-in and was **not** enabled in A2E. The audio render callback never ran during A2E measurements. |
| EVE display | **Modelled** | Command and display-list interpreter with screenshots |
| Inputs | **Injected** | Button, pad, knob and encoder events are delivered as real listener calls at the stock input-poll safe point |
| A2E harness code | **Research code, emulator-only placement** | Linked by the production `link.py` at `0x60800000`, which is erased flash in the emulator, checked as all `0xFF` before loading. It is written into emulator memory only. This is **not** a device placement claim. Placement evidence is the dry link into the real extension region (`LINKED_CAPACITY_RECHECK.md`). |
| Harness invocation | **Authentic slot, host-initiated call** | The harness runs only when the authentic main loop reaches `cfw_app_update`. The emulator stops there, and `vp.call_fn` runs the harness on the firmware stack (SP − 0x80), then resumes. Emulated time does not advance during the call. |
| Host reference (`tests/a2e_host_ref.c`) | **Host** | x86-64 build of the same frozen engine, reader and session sources |

## What the emulator can establish

- Authentic stock import, from WAV file to pool entry to planar PCM, byte for byte.
- Authentic `fw_operator_new` behaviour for one allocation: return value, alignment, free-list or
  `sbrk` accounting, and coexistence with the live Genesis object.
- Correct execution of the Thumb-2/VFP machine code produced for the target, including compiler
  runtime calling conventions. This is how A2E caught the A2D helper ABI defect
  (`NATIVE_ALLOCATOR_VALIDATION.md`, `FIRMWARE_BACKED_DSP_RESULTS.md`).
- That `cfw_app_update` is called by the authentic main loop: 6622 calls in 500 emulated ms.
- Instruction counts and stack depth of one cooperative step.

## What it cannot establish (A2E makes no such claim)

- Device timing: cycles, cache and SDRAM wait states, or the device's `cfw_app_update` call rate.
- Interaction with live audio rendering or DMA. The audio path was not modelled in A2E.
- Device heap capacity. Free-list size depends on boot history, and the USB stack never enumerates
  in the emulator, so its allocations may differ.
- Physical SD timing, card variants, or the hardware out-of-memory experience. The OOM path is
  analysed statically only and was never triggered.
- Any hardware behaviour. No hardware was used.
