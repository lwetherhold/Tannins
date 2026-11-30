# Incoming photos (species-level labels)

Drop photos into the folder that matches the animal. **One class per folder.** Partner scope is narrowed below — only collect those types.

| Folder | Class to use | Collect only | Notes |
| --- | --- | --- | --- |
| `african-dwarf-frog/` | African dwarf frog | ADF | Already in phase-1 classifier |
| `neocaridina/` | Neocaridina shrimp | Neo (any morph OK for now) | Already in phase-1 |
| `danio/` | Zebra danio | **Gray zebra danio** | Partner — not wild-type-only if gray/silver wild-type stripes; skip fancy long-fin / other danio species |
| `molly/` | Molly | **Orange and black** mollies | Partner — skip other colors |
| `platy/` | Platy | **Orange and black** platies | Partner — separate class from molly |
| `guppy/` | Guppy | Guppy (any common fancy OK unless partner narrows later) | Partner — not in classifier yet |
| `kuhli-loach/` | Kuhli loach | Common kuhli / Pangio | Partner — not in classifier yet |

## Rules

- Put **only that animal** in the photo when you can (or crop tight later).
- Any filename is fine; we will rename/prefix when ingesting into `data/images/`.
- Prefer JPG/PNG. HEIC is OK if we convert on ingest.
- Do **not** mix species in one folder (molly and platy are separate).
- Stick to the color/type notes above for partner fish so the class stays consistent.

## After photos are here

Tell the project to ingest them (resize into `data/images/`, update the split, retrain). Until then these folders are just a drop zone. Raw incoming files are gitignored so large dumps stay local.
