# Incoming photos (species-level labels)

Drop photos into the folder that matches the animal. **One species (or common aquarium kind) per folder** — not every color morph.

| Folder | Class to use | Notes |
| --- | --- | --- |
| `african-dwarf-frog/` | African dwarf frog | Already in phase-1 classifier (`own_frog_*` / `frog_inat*`) |
| `neocaridina/` | Neocaridina shrimp | Already in phase-1 (`own_shrimp_*` / `neo_inat*` / `rf_neo_*`) |
| `danio/` | Danio (zebra / common aquarium danio) | Partner photos — not in classifier yet |
| `molly/` | Molly | Partner photos — not in classifier yet |
| `guppy/` | Guppy | Partner photos — not in classifier yet |
| `kuhli-loach/` | Kuhli loach | Partner photos — not in classifier yet |

## Rules

- Put **only that animal** in the photo when you can (or crop tight later).
- Any filename is fine; we will rename/prefix when ingesting into `data/images/`.
- Prefer JPG/PNG. HEIC is OK if we convert on ingest.
- Do **not** mix species in one folder.
- Do **not** make subfolders for color morphs (skittles vs cherry, fancy guppy colors, etc.).

## After photos are here

Tell the project to ingest them (resize into `data/images/`, update the split, retrain). Until then these folders are just a drop zone. Raw incoming files are gitignored so large dumps stay local.
