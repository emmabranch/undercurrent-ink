# undercurrent.ink

Data art posters by Emma Branch, made from real open data. Live at https://undercurrent.ink (once the domain is connected).

## How it works
- `posters.json` lists every theme and poster. A poster with `"status": "live"` becomes a glowing knot in the river and gets its own page; `"soon"` shows a hollow knot.
- `posters/<number-slug>/` holds each poster's build scripts and data. Its `out/` folder (master PNG and social exports) stays on the build computer and is not in the repo; the site uses `out/*_master.png`.
- `social/` holds the Instagram and Reddit posts for each poster (not in the repo).
- `src/build.py` writes the site into `docs/`: the homepage, one page per live poster, the poster images, downloads, link-preview cards, and `404.html`. GitHub Pages serves `docs/` on `main` at undercurrent.ink (`docs/CNAME`).
- `docs/js/river.js` draws the river, the knots, and the zoom into each poster.

## Build and preview (Terminal)
```
cd ~/projects/undercurrent-ink
python3 src/build.py
python3 -m http.server 8000 --directory docs
```
Then open http://localhost:8000.

## Design rules
- Gallery website: `UNDERCURRENT_DESIGN.md`.
- Posters: `UNDERCURRENT_POSTER_RULES.md`.

## Licence
- Code: MIT (see LICENSE).
- Posters: © Emma Branch, licensed CC BY-NC 4.0 (share and adapt with credit, not for commercial use).
- Drawings, the logo, and handwriting: © Emma Branch, all rights reserved.
- Data: each poster's data credit and licence are on its page.
