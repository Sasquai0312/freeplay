# Correction

One check, immediately before `fw_file_open` in `a2jh1_read_rhythm`. The compiler inlines that function into `genesis_audio_load`.

```c
extern int genesis_heap_fits(u32 n);
#define FIL_PAYLOAD 0x250u

if (!genesis_heap_fits(FIL_PAYLOAD))
    return 0;
if (!fw_file_open(fil, GAR_PATH, 0x01u))
    return 0;
```

`0x250` is the payload `fw_file_open` loads into r0 before `bl 0x600aab64`. The corrected image still does that, after the check:

```text
6019a904 mov.w r0, #0x250
6019a908 bl    genesis_heap_fits
6019a90c cmp   r0, #0
6019a90e beq   <existing failure return>
6019a916 bl    fw_file_open
```

A 0 return leaves `genesis_audio_load` on the path it already uses when the read fails. `genesis_audio_load` has already called `genesis_audio_retire`, so the phase is `GA_CANCELLED` and `GA_DONE` is not published. `generate_audio` then calls the existing `invalidate`, sets `ST_ERR`, and shows "No record". No new status string and no new allocator were added.

`invalidate` clears `prev.valid`, `n_ev`, `confirm_replace`, and `dest_fp_hash`. It does not change `recovery`. The native pattern is not written because Apply is not reached with a valid preview.

`operator new`, the flag at `0x20004c94`, and the branch at `0x600ad6a0` are the stock bytes. `genesis_ui.c` and `genesis_audio.c` hashes are unchanged. `genesis_audio_load`'s prologue is still two pushes and `sub sp, #0x104`.
