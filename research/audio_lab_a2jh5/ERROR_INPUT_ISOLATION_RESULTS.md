# A2J-H5 error-input isolation

On frozen H4 image with hooked `fw_in_encoder` (`0x600d9e5c`):

| ID | Result | Evidence |
|---|---|---|
| H5-D15 | **PASS** | `fw=0`, `st=2`, no stock menu captions |
| H5-D16 | **PASS** | Shift+encoder isolated |
| H5-D17..D18 | **PASS** | click / shift+click stay Genesis-owned |
| H5-D19 | **PASS** | Bottom cannot apply (`applied=0`) |
| H5-D20 | **PASS** | ordinary exit |
| H5-D21 | **PASS** | after exit `fw=3` |

Confirms A2J-H4 correction on the integrated image.
