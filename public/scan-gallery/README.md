# Scan gallery (held-out test photos)

Photos shown on **Scan** for picking a demo image. These must **not** be in the training set.

```
public/scan-gallery/
  mine/       ← your held-out photos
  partner/    ← Adelina’s web / real photos (also held out)
  manifest.json
```

## Add a photo

1. Drop the image into `mine/` or `partner/`.
2. Append an entry to `manifest.json`:

```json
{
  "id": "mine/tank_01.jpg",
  "source": "mine",
  "caption": "optional short note",
  "expected": null
}
```

`id` is the path under `scan-gallery/` (same as the file path). Optional `expected` can be a `classifierId` later for scoring.

3. Commit + push so Pages picks it up.
