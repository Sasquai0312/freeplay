# A2J-H3 matched fixture provenance

All snaps were built with the H2A corrected PPF (`3fe9405180…c2fef3`) and `make_matched_snap.py` / equivalent stage, with GAR/fixture written **before** `stage.stage`. No post-restore `prepare_card` during experiment boots.

| Work | Role | Snap SHA-256 | SD SHA-256 |
|---|---|---|---|
| `/tmp/a2jh3-work` | Valid 80-byte `s64.gar` | `588af11f15ebb420abd430aedb6894bbacde5f5597f92ea2e90a9ca486ccaaa9` | `7b9c401f87781ac33e34014bdb4c4b6279ec6eb8c5483a4438fbfd7e406b3666` |
| `/tmp/a2jh3-work-miss` | Missing `/AudioLab/source.gar` | `209c3cced7d0fb9a8e67b7d7da253f73a76532dd35ca1d9f4a09653bb4b176a2` | `faf779d51e0a13a6fb67dcd547ba23a8d55769596f5f591340718907ffe9e248` |
| `/tmp/a2jh3-work-trail` | 81-byte trailing GAR | `6afe3b610cae3bc76b94784f4a677528a3b493e016386bd4d9bd35df1bcf41f9` | `47bf1eeebe69ed68895fb847354351ef59efcd88f9e9d4e22b26a02fae1ea726` |
| `/tmp/a2jh3-work-trunc` | Truncated 40-byte GAR | `b5c59fd57f429c83e65ccd20c56b4571e94e9c590d26e75c9d32b0e558b3dbfe` | `f5c56188ec9e5c0a2bc906ddd7aa946a20de7d00364afeda0986ddde0e955802` |

| Item | Value |
|---|---|
| GAR `s64.gar` SHA-256 | `6c69fcdf0e750c5f7ca6a7c6beeedc8096a2017163d46ff680d81e92b1e3d158` |
| SD source template | `/tmp/a2jh1f-vplay/sd.img` |
| Link map | Copied from H2A build `/tmp/a2jh2a-corr-work/link.map` |
| Symbol map provenance | Same H2A build; `genesis_audio_load` `@ 0x6019a8a9`, `genesis_heap_fits` `@ 0x6019a74d` |

## Contract preserved

- A2J-H1G3A matched-snapshot contract: firmware image under investigation ≡ snap executable layout.
- Do not restore RAM containing pointers from a different executable layout.
- Do not modify baked fixtures after snapshot restoration (H3 experiments use dedicated snaps for miss/trail/trunc).

JSON mirror: `evidence/fixture_provenance.json`.
