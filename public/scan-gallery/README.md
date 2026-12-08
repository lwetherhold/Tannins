# Scan test gallery

Photos on **Scan → test gallery**. The Scan UI groups **Personal** (Critters / Random) vs **Public** (care-guide stills + outside pilot + challenge). Training overlap is checked **per image** (`overlapStatus`).

```
public/scan-gallery/
  personal/
    critters/        ← held-out tank photos (often unlabeled)
    random/          ← non-target / odd shots
  public/            ← care-guide Commons stills (demo_reference)
  external_pilot/    ← small licensed Commons pilot for supported classes
  challenge/         ← harder / unsupported examples
  manifest.json      ← v3 metadata
  CREDITS_EVAL.md    ← licenses for pilot / challenge downloads
```

## Sets

| `set` | Role | Formal single-label score? |
| --- | --- | --- |
| `held_out` | Personal candidates | No until verified labels + clean overlap |
| `external_pilot` | Licensed Commons pilot | Yes when `scorable` and not multi/ambiguous |
| `challenge` | Reflections, blur, multi-animal, unsupported, random | No (exploratory) |
| `demo_reference` | Care-guide stills | No |

## Rebuild

Enrich / finalize (preferred after visual review):

```bash
python scripts/finalize_eval_gallery.py
python ml/evaluate_scan_gallery.py
```

Personal tank rebuild from a local folder (destructive to `personal/` + `public/`):

```bash
python scripts/build_scan_gallery.py "/path/to/Test Gallery"
```

Then re-run finalize so Commons pilot / challenge folders are not wiped without restore.
