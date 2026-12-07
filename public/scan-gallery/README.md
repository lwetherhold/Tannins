# Scan test gallery

Photos on **Scan → test gallery**. These should **not** be training images.

```
public/scan-gallery/
  personal/
    critters/   ← your tank animals
    random/     ← non-target stuff (birds, dog, …)
  public/       ← partner web / public photos (later)
  manifest.json
```

Rebuild from a local folder:

```bash
python scripts/build_scan_gallery.py "C:/path/to/Test Gallery"
```
