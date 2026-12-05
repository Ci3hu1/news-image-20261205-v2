# The World Today — 5 December 2026

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/Ci3hu1/news-image-20261205-v2/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/Ci3hu1/news-image-20261205-v2/reward.svg)](https://make.fun/bounty/news-image-20261205)

A one-image world-news poster for 5 December 2026: 32 stories, 7 regions,
6 continents. Built for the [make.fun news-image-20261205 bounty](https://make.fun/bounty/news-image-20261205).

Referral code: `cc7tcnw6`

## Layout

- Masthead with the edition date, then a red ticker with the three biggest headlines.
- Hero: the F-16 down over the Strait of Hormuz, with the Saronic Corsair
  drone-boat rescue — the 2nd such rescue.
- A real equirectangular world map with 13 numbered pins and a legend.
- Six illustrated front-page cards, then an ALSO TODAY list where every story
  carries a one-line deck, not a bare headline.
- The excluded-stories strip is headed NOT IN THIS EDITION so it cannot be
  misread as off-day content.

## Files

- `STORIES.md` — the 32 verified stories (single source of truth).
- `render_poster.py` — build-time Pillow renderer (parses STORIES.md).
- `main.py` — stdlib-only entrypoint: copies the pre-rendered `entry.png`
  to `MAKEFUN_OUTPUT_DIR` (or `/output`). The grader runs Python 3.13
  stdlib-only, so no third-party import may appear here.
- `entry.png` — the rendered 1024×1024 poster.
- `tests/test_main.py` — parser counts, date-trap check, numbers
  consistency, 300px Laplacian sharpness, determinism, stdlib-venv runs.

## Build

```sh
python3 render_poster.py
python3 -m unittest discover -s tests -v
```
