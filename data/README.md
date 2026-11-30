# Data

`images/` holds 302 resized JPEG copies (longest side 384 px) for the phase-1 frog vs shrimp task.
Labels come from filename prefixes. Full per-file origins are in `SOURCES.md`.

`incoming/` is the species-level drop zone for new photos (danio, molly, guppy, kuhli loach, plus more frogs/shrimp).
See [`incoming/README.md`](incoming/README.md). Image files there stay local (gitignored); only the empty folders are tracked.

| Prefix | Class | Count | Origin |
| --- | --- | --- | --- |
| `own_frog_*` | African dwarf frog | 85 | Project owner's own photos |
| `own_shrimp_*` | Neocaridina shrimp | 147 | Project owner's own photos |
| `frog_inat*` | African dwarf frog | 18 | iNaturalist observations |
| `neo_inat*` | Neocaridina shrimp | 27 | iNaturalist observations |
| `rf_neo_*` | Neocaridina shrimp | 25 | Roboflow Universe, "Dwarf-Shrimp Detection Dataset" |

## Before making this repository public

- **Own photos:** fine to share if you are comfortable with it. Check that no people or faces appear in the background.
- **iNaturalist:** photos carry per-observer licenses (some are non-commercial or require attribution). Verify each
  observation's license and credit the observers before redistributing the images.
- **Roboflow:** the license of the dwarf-shrimp dataset has not been verified. Check it before redistributing, or
  remove the `rf_neo_*` files (the pipeline will simply use fewer images).
- The website publishes thumbnails of a few **own** photos only (`public/examples/`). Public photos are not shown.

The original, full-size photos are not in this repository. `ml/make_data.py` rebuilds `images/` from them.
