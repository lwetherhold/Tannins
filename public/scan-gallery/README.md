# Scan test gallery

Photos on **Scan → test gallery**. Held-out tank photos should **not** be training images. Commons care-guide stills are also listed under Critters so you can try Scan on clear species shots.

```
public/scan-gallery/
  personal/
    critters/   ← tank animals + guide_* Commons care photos
    random/     ← non-target / odd shots (birds, dog, misc)
  public/       ← partner web dumps (later)
  manifest.json
```

Rebuild personal tank photos from a local Test Gallery folder:

```bash
python scripts/build_scan_gallery.py "C:/path/to/Test Gallery"
```

Then re-copy care-guide stills / re-apply Random moves if needed (see gallery update notes in `docs/PRODUCT.md`).
