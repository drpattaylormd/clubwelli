# clubwelli.com

Club Welli landing site (GitHub Pages, main branch root, custom domain clubwelli.com).

- Edit pages in `_src/build.py`, then run `python3 _src/build.py` to rewrite `index.html`, `events/`, `coaching/` and `apparel/`.
- Blocks marked `<!-- placeholder -->` are draft copy to replace.
- Signup forms post to Kit once `KIT_FORM` is set in `_src/build.py`; each page adds its own tag.
- The intro video is made with Remotion (`~/welli-motion`, composition `ClubIntro`).
- The Health tab links to https://welli.health. The whole site is `noindex` until launch.
