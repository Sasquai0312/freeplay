# Genesis Audio Lab — Phase A2B

Embedded resource validation & integration preflight. **No flash, Apply, or production UI.**

- Primary: **`AUDIO_DSP_EMBEDDED_RESOURCES_PARTIAL`**
- Acquisition (independent): **`NATIVE_AUDIO_ACQUISITION_SUPPORTED`**
- A2C: **`READY_FOR_A2C_RESTRICTED_RESEARCH`**

## Reproduce

```bash
cd research/audio_lab_a2b
make frozen
make test profiles cost thumb-link
```

See `A2B_IMPLEMENTATION_REPORT.md`.
