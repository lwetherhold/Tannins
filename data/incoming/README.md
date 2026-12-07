# Incoming photos (species-level labels)

Prefer Adelina’s taxonomy (also in `src/data/labelClasses.json`). Partner crops from
[fish-detect](https://github.com/Adelina805/fish-detect) are already ingested into `data/images/`
as `adelina_<class>_…jpg`.

| Folder / class id | Collect / notes |
| --- | --- |
| `african-dwarf-frog/` | ADF (also in phase-1) |
| `neocaridina/` | Neo shrimp (phase-1) |
| `zebra_danio` / `danio/` | Gray zebra danio |
| `celestial-pearl-danio/` | Celestial pearl danio (CPD) — taxonomy + guide added; photos needed |
| `platy/` | Platy (orange/black for partner set) |
| *(deferred)* | Ghost shrimp, pinocchio shrimp — wishlist only, not collecting yet |
| `male_guppy` / `female_guppy` / `dumbo_guppy` | Guppies — **dumbo merges to male_guppy for training**; original label stays in the filename |
| `endler_guppy` | Keep **separate** from common guppies |
| `betta/`, `neon_tetra/`, `golden_tetra/`, `kuhli_loach/` | As labeled in fish-detect |

## Dumbo guppies

Dumbo is a fancy **guppy morph** with oversized pectoral fins (“ears”). In the trade they are usually males. Same care as other guppies, so `classifierId` maps `dumbo_guppy` → `male_guppy`, while files keep `adelina_dumbo_guppy_…`.

## After new photos land

Run `python ml/ingest_partner.py` (or drop into these folders and tell the project to ingest).
