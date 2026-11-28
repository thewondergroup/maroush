# Maroush website: refined version

The look and layout of the live maroush.com site, tidied up: dark top bar with red blocks, centred logo over a
photo header, bold serif capitals, white cards overlapping photographs. The homepage follows the live homepage
section by section; the inner pages are the same pages as the other two versions.

- New design: `/` (repo root)
- Classic version: `/classic/`
- Refined version: `/refined/`

After rebuilding the root pages, run `python3 src/make_refined.py` to refresh this folder.
The look lives in `assets/refined.css` (loaded on top of `site.css` and `classic.css`).
