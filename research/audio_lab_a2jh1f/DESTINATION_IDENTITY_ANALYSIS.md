# Destination identity

`hash_dest` mixes step on/chord/note/velocity/duration and the pattern length. It does not mix the project name. `pattern_id` is stored beside the hash and checked on Apply. Track is the index used to read those steps. None of those fields is a project id.

## Observed collision of the pattern and track tuple

| | Boot project | Gamma01 | Delta01 |
|---|---|---|---|
| Live pattern id | 0 | 0 | 0 |
| Track | 8 | 8 | 8 |
| Native length | 64 | 16 | 16 |
| Sample identity | no pool row at boot | `gamma`, SHA-256 `a0aa500f…` | different PCM, SHA-256 `4571880c…` |

Gamma and the boot project share pattern 0 and track 8 and still differ in name, sample, and pattern length. Delta shares pattern 0 and track 8 with Gamma and differs in name and sample hash. A matching destination tuple is not a matching project.

The collision did not become a stale Apply. The leave had already cleared the hash and the preview, so Apply in the new project had nothing from the old project to write. The fresh Gamma hash was `1813530031`. Project A's hash was `882377695`.

This is a demonstrated case of the same pattern id and track in two projects. It is not a hypothetical second collision beyond the fixtures. It is also not proof that every future project will reuse id 0. The protection that held here was the Genesis visit lifetime: the preview is retired when the view is left, before the menu can load another project.
