# Remaining feature budget

Production `1.3.0-FreePlay0.2g`.

| Resource | Alpha 1 | G6B `0.2f` | This image |
|---|---:|---:|---:|
| Extension used | 56,136 | 60,784 | 60,404 |
| Extension capacity | 65,536 | 65,536 | 65,536 |
| Extension free | 9,400 | 4,752 | 5,132 |
| Protected reserve | 2,048 | 2,048 | 2,048 |
| Feature budget | 7,352 | 2,704 | 3,084 |
| Cave used | 15,910 | 15,910 | 15,910 |
| Cave free | 474 | 474 | 474 |
| Static CFW RAM | 256 / 256 | 256 / 256 | 256 / 256 |
| UI object | 3,124 | 3,200 | 3,200 |

The 380 bytes recovered from G6B raise the feature budget from 2,704 to 3,084. The 2,048-byte reserve is intact. The preferred 2,048-byte recovery was not reached. A later feature that needs more than 3,084 extension bytes has to come from a measured cut of an existing section, not from the reserve and not from a new region.

Cave free space is 474 bytes. Static CFW RAM has no spare byte. The snapshot stays on the stack (528 bytes). No new cave hook and no new static allocation were added.

Diagnostic extension is 61,236 of 65,536. That image keeps the harness entry points and is not the card image.
