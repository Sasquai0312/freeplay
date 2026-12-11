# A2H §12: the seven remaining interrupt call sites

**Result: three of the seven sites are now closed exactly. Vector 116 and the three USB sites stay
`PARTIALLY_RESOLVED` (static; emulator observations support but do not decide).**

- **Closed exactly, no allocator reach:** the two eDMA downstream sites and newlib `_raise_r`. All 16 eDMA
  vectors now reach no allocator, not even through over-approximate candidates.
- **USB:** the three first-level target sets are exact (one is literal-complete with a stack residual),
  but about 100 downstream USB class sites are still over-approximate.
- **Vector 116:** the invoker is still not established.

No previously resolved site was reopened. The other 31 first-level sites keep their A2G resolution, and
the inventory still has 38 first-level sites.

Tools are reused unchanged:
- `research/audio_lab_a2g/tools/irq_inventory.py` for whole-program recovery;
- `research/audio_lab_a2g/tools/slot_writers.py` for the linear-sweep writer search.

The only new input is the pin file `results/irq/a2h_manual_resolutions.json`. It contains the A2G groups
unchanged plus six A2H groups, each with its evidence and residual. Image: stock PlayPlus v1.3.0 code
inside the F6g candidate. The CFW extension does not touch any of these functions.

## 1. Inventory before and after

| Quantity | A2G | A2H (A2H pins) |
|---|---|---|
| First-level sites | 38: 31 `RESOLVED_NO_ALLOCATOR_REACHABILITY`, 7 `PARTIALLY_RESOLVED` | 38: **34** resolved without allocator reach, **4** `PARTIALLY_RESOLVED` |
| Vectors that reach an allocator over exact edges only | none | none |
| Vectors that reach an allocator if over-approximate candidates are included | 16–31 (eDMA), 116, 128, 129 | **116, 128, 129** |
| Interrupt-reachable instructions / indirect sites | 231 751 / 4 000 | 236 312 / 4 055 (the exact USB targets pull in more code) |
| Whole-inventory classification | `UNRESOLVED` 78, `PARTIALLY_RESOLVED` 3 784, resolved-no-reach 72, resolved-reach 66 | 78, 3 834, 77, 66 |

Evidence:
- `results/irq/irq_inventory.json` and `irq_inventory_run.log`;
- the A2G figures in `research/audio_lab_a2g/results/irq/`.

## 2. Per site

### 2.1 eDMA LPSPI completion: `0x600b8184` (inside callback `0x600b8135`, vectors 16–31)

| Item | Finding |
|---|---|
| Mechanism | `bx ip` tail call to `handle->callback` (`handle+0x34`, user data `+0x38`) in `LPSPI_MasterEdmaRxCallback` `0x600b8134` |
| Provenance | `+0x34`/`+0x38` are stored only by `LPSPI_MasterTransferCreateHandleEDMA` `0x600b818c` (`strd r7, r6, [r4, #0x34]`; r7 = its r2) |
| Registration | Whole-image sweep: one `bl 0x600b818c` (at `0x600b5822`), no `b.w`, no literal. It passes r2 = literal **`0x600afe49`** and handle `0x200069b8`. The other callee given that handle (`0x600b81c8`) stores only `+0x10`, `+0x14` and `+0x30` |
| Target set | {`0x600afe49`}, **exact** |
| Allocator reach | none: `0x600afe49` → `LPSPI_MasterTransferAbortEDMA` `0x600b8608` → ITCM `EDMA_AbortTransfer` `0x13e2d` (a leaf; register stores only), then sets byte `0x20005e4c` |
| Synchronisation | Not needed: no heap access |
| Classification | `RESOLVED_NO_ALLOCATOR_REACHABILITY` |
| Residual | A struct copy of the handle by unrecovered code is not excluded by construction; none was found |

### 2.2 eDMA SAI TX completion: `0x600ba114` (inside callback `0x600ba0b9`)

| Item | Finding |
|---|---|
| Mechanism | `bx ip` to `handle->callback` (`+0x10`), guarded by `cbz r5` |
| Provenance | `+0x10` is stored only by `SAI_TransferTxCreateHandleEDMA` `0x600ba168` (`strd sb, r8, [r4, #0x10]`; sb = its r2) |
| Registration | One `bl 0x600ba168` (at `0x600b578a`), no `b.w`, no literal. It passes **r2 = 0** for handle `0x20006a5c`. The other callee given that handle (`0x600ba238`) stores only `+0x14` |
| Target set | ∅, **exact**. The callback is NULL and the guard skips the call |
| Classification | `RESOLVED_NO_ALLOCATOR_REACHABILITY` |

With both downstream sites closed, every eDMA vector (16–31) reaches no allocator, even with
over-approximate candidates elsewhere. The audio callback `0x13a81` was already closed in A2G.

### 2.3 newlib `_raise_r`: `0x601517a2` (counted under vector 116 in A2G)

| Item | Finding |
|---|---|
| Mechanism | `blx r3` with r3 = `reent->_sig_func[sig]` (`reent+0x44`), taken only when the table pointer is non-NULL; otherwise `_kill_r` |
| Provenance | Only newlib `_init_signal_r` creates the table: `_malloc_r(reent, NSIG*4)`, then a store to `+0x44` |
| Evidence | All 13 `bl` callers of `_malloc_r` and its single `b.w` tail caller (`0x60153af0`, `realloc(NULL)`) were enumerated. None stores the result to `+0x44`, and no literal of `_malloc_r` exists. `slot_writers.py` finds no direct store to `0x20001630` (`_impure_data+0x44`). `raise` (`0x601517a8`) has one caller, `abort` (`0x60150814`: `raise(SIGABRT)` then `_exit`). `_raise_r` has no `bl` callers |
| Target set | ∅, **exact** under the residual |
| Classification | `RESOLVED_NO_ALLOCATOR_REACHABILITY` |
| Residual | A store at offset 0x44 through an unrecovered alias of the reent pointer is not excluded by construction; none found. The A2H runtime watch on `0x20001630` (every Apply case) recorded no write |

### 2.4 USB device callback: `0x600c25aa` (handler `0x600c25c0`, vectors 128/129)

| Item | Finding |
|---|---|
| Mechanism | `blx r3`, r3 = `[handle+0x90]` (device callback); device handle `0x20008a00` |
| Provenance | `USB_DeviceInit` `0x600c268c` stores `+0x90` from its r1 (`str.w r8, [r5, #0x90]`) |
| Registration | One `bl 0x600c268c` (at `0x600c5d3a`), no `b.w`, no literal. It passes r1 = literal **`0x600c5c85`** |
| Target set | {`0x600c5c85`}, exact |
| Allocator reach | Only through downstream over-approximate sites (`0x600c5cba` dispatches class callbacks; see §2.7) |
| Classification | `PARTIALLY_RESOLVED` (exact target; downstream over-approximate) |

### 2.5 USB controller control: `0x600c256e`

| Item | Finding |
|---|---|
| Mechanism | `[[handle+0xc]+0x14]` |
| Provenance | `handle+0xc` is stored only in `USB_DeviceInit` (`str r3, [r5, #0xc]`, r3 = literal `0x60077e24`). That literal is the const EHCI interface table in flash |
| Target set | Table word `+0x14` = {`0x600c1df5`} (`USB_DeviceEhciControl`), exact. The table is read-only |
| Classification | `PARTIALLY_RESOLVED` (exact target; downstream over-approximate) |

### 2.6 USB endpoint callbacks: `0x600c253c`

| Item | Finding |
|---|---|
| Mechanism | `blx r4`, r4 = `[handle + 0x94 + 12*ep]` |
| Provenance | Non-zero stores come only from `USB_DeviceInitEndpoint` `0x600c27c0` (`0x600c27e8`/`0x600c27f2`, from the caller's struct). The stores at `0x600c2596`, `0x600c26ee` and `0x600c2882` write zero |
| Registration | 8 `bl` callers, no `b.w`, no literal. Each builds the callback struct on its stack from pc-relative literals: {`0x600c2f31`, `0x600c4115`, `0x600c3f45`, `0x600c44e1`, `0x600c4521`, `0x600c4501`, `0x600c4d25`, `0x600c4d05`, `0x600c4ce9`, `0x600c571d`, `0x600c56fd`} |
| Target set | Those 11 literals, **literal-complete but not exact**. Callers `0x600c45e6` and `0x600c46ca` store the callback word only on some loop paths (bulk or interrupt IN). On the other paths the stack word is whatever the previous iteration or frame left. The inventory tool marks the pinned site complete, but **A2H classifies it `PARTIALLY_RESOLVED`** |
| Allocator reach | Through the class layer only: `0x600c44e0` → indirect `0x600c44f6` (`[[class+4]]`, the class callback) → … |

### 2.7 What keeps USB partial

The witness the tool reports for vectors 128/129 is:

```
0x600c61b0 → 0x600c2100 → 0x600c25c0 → 0x600c253c → 0x600c44e0 → 0x600c44f6 (indirect, field) →
0x600ac300 → 0x600ac310 (indirect, virtual) → 0x600abfcc → operator new
```

Both indirect steps after the first level are over-approximate:
- **`0x600c44f6`.** The real class callbacks come from the class config list `0x200005f8` (in `.data`;
  booted values equal the flash initialisers). They are {`0x600c66f9`, ITCM `0x1342d` (twice),
  `0x600c5e21`, `0x600c6319`}, plus the device-callback list `0x600c5fe1`. `0x600ac300` is not one of
  them; it enters the candidate set only through field-offset over-approximation.
- **`0x600ac310`.** This is a virtual call on the input listener object `[[0x20003044]+0xb50]`. In the
  booted emulator its vtable (`0x6007b27c`) slot 0 is **`cfw_in_pad` (`0x6018fad1`)**, the existing CFW
  input hook. Its siblings are `cfw_in_button`, `cfw_in_knob` and `cfw_in_track`. `cfw_in_pad` records
  activity and forwards to the stock `fw_in_pad`; it makes no CFW allocation itself.

About 100 further USB class-layer sites are still over-approximate (`results/irq/irq_inventory.json`;
functions `0x600bfc34`–`0x600c75fa`, mostly field-offset candidates and one 74-candidate virtual call at
`0x600c65a8`). Pinning the class-callback sites to the config list would be the next step. It would not
close the virtual calls in the class drivers. USB therefore stays partial in A2H.

### 2.8 Vector 116 (GPT1): `0x600b1182`

| Item | Finding |
|---|---|
| Mechanism | `blx r3`, r3 = `[[0x200064c0]+0xc]` (invoker of a `std::function`-like object; an empty object calls `0x6016041e`) |
| Holder provenance | `0x200064c0` is written only at `0x600b11a2` inside the GPT1 one-shot arm `0x600b1198`, which stores its r0. The GPT1 base is referenced only by the handler `0x600b1168` and the arm |
| Registration | `0x600b1198` has exactly one caller, `0x600ae39c`, in the **GPIO2 pins 0–15 handler (vector 98, `0x600ae37c`)**. That handler arms GPT1 for 5000 µs with r0 = `[0x20005df0]` and sets `[[0x20005df4]+0x1fc] = 1` |
| Callable provenance | The literals `0x20005df0`/`0x20005df4` occur **only** in the vector-98 handler's pool (`0x600ae3ac`/`0x600ae3b0`). No literal-based store to either word exists anywhere in the image. The remaining candidate writers are computed-address stores: callees given the `0x20005a10` struct (offset `0x3e0`), and the per-button timestamp table `0x20005b68 + 4*idx` at `0x600adef8`, which would need `idx = 162` |
| Runtime (emulator) | Boot snapshot: `0x200064c0`, `0x20005df0` and `0x20005df4` are all 0; GPT1 registers were never written. GPIO2 IMR = `0xc0100100`: pin 8 is unmasked, and pin 8 is served by the vector-98 handler. The A2H harness watches all three words in every Apply case (`case_*.json`, `irq_watch`) |
| Target set | **Not established.** 80 over-approximate virtual-call candidates remain; some reach `_malloc_r` or `operator new` (witness `0x600b1182` → `0x6011a410` → `operator new`) |
| Classification | `PARTIALLY_RESOLVED` |
| Pre-existing stock observation | If the pin-8 interrupt fired while `[0x20005df4]` is NULL, the handler would store a byte at address `0x1fc` (ITCM) and arm GPT1 with a NULL holder. That is a stock path, recorded and not changed. The device presumably sets the callable before enabling that interrupt, but this is not shown |

Per the brief, a finite set of observed targets would not establish an exhaustive set. Here not even one
target was observed: the callable is NULL in every emulator state recorded.

## 3. Summary table

| Site | Vector | Target set | Exact | `_malloc_r` / heap reach | Classification |
|---|---|---|---|---|---|
| `0x600b8184` | 16–31 | {`0x600afe49`} | yes | none | resolved, no reach |
| `0x600ba114` | 16–31 | ∅ (NULL, guarded) | yes | none | resolved, no reach |
| `0x601517a2` | (116) | ∅ (no signal table) | yes (residual: aliasing) | none | resolved, no reach |
| `0x600c25aa` | 128/129 | {`0x600c5c85`} | yes | downstream over-approximate only | partial |
| `0x600c256e` | 128/129 | {`0x600c1df5`} | yes | downstream over-approximate only | partial |
| `0x600c253c` | 128/129 | 11 literals | no (stack residual) | downstream over-approximate only | partial |
| `0x600b1182` | 116 | unknown | no | over-approximate candidates reach the allocator | partial |

Other heap mutators: the free side (`_free_r`, `operator delete`) and the heap variables
(`__malloc_free_list`, `__malloc_sbrk_start`, the `_sbrk` heap end) are reached under the same
conditions as the allocator. They are reachable only with over-approximate candidates, from vectors 116,
128 and 129 (`isr_reaches`, `handlers_reaching_allocator_with_candidates`).
