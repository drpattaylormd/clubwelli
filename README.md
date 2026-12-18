# clubwelli.com

Club Welli site (GitHub Pages, main branch root, custom domain clubwelli.com). The whole site is `noindex` until launch.

- Edit pages in `_src/build.py`, then run `python3 _src/build.py` to rewrite every page in the repo root.
  `write()` refuses em or en dashes and prices in the output.
- Styles: `assets/club.css`. Photos: free Unsplash stock in `assets/photos` (2400 px + 900 px), listed in
  `_src/photos.json`; the build writes `assets/photos/CREDITS.md`.
- Welli Shop: `_src/merch.json` (products, colorway and logo placement images, swatches). Each product gets `shop/<slug>/`.
- Live Welli: markdown posts in `_src/journal/*.md`. A post publishes when its `date` is today or earlier in
  America/Denver; `TBD` never publishes. `.github/workflows/daily-build.yml` rebuilds daily at 13:00 UTC and
  pushes any changes. Preview unpublished posts locally with `python3 _src/build.py --drafts` (then run the
  normal build again before committing).
- Signup forms post to Kit: each page has its own form (`KIT_FORMS` in `_src/build.py`).
- The intro video is made with Remotion (`~/welli-motion`). The Health tab links to https://welli.health.
