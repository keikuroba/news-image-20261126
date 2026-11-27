# Thursday 26 November 2026 — the world in one image

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/keikuroba/news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/keikuroba/news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

A hand-drawn newspaper front page that packs Thursday 26 November 2026
into a single picture — five illustrated stories and a ticker of the
rest of the day:

- **Lead — Tariffs.** The US proposes country-specific tariffs on 14
  trading partners — including China, the EU, Japan and India — aimed at
  what it calls structural factory overcapacity. The highest rates hit
  China, blamed for flooding world markets with cheap exports.
- **Disaster — Cairo.** A fuel tanker overturns and bursts into flames
  on the ring road around Cairo; at least 31 people die and about 21
  are hurt, Egypt's health ministry says. Flames spread to nearby cars
  and motorcycles.
- **Conflict — Ras Tanura.** Yemen's Houthis claim attacks on Saudi
  Arabia, including the Ras Tanura refinery and the Riyadh finance
  district. Oil prices rise more than 1%. Separately, at least two
  ships strike Iranian mines near the Strait of Hormuz.
- **Conflict — Savasleyka.** Ukraine says it hit five Russian military
  jets at Savasleyka airfield in the Nizhny Novgorod region. Kyiv is
  also hit by ballistic missiles.
- **Space — Tiangong.** Pakistan's Muhammad Zeeshan Ali reaches China's
  Tiangong station aboard Shenzhou-24 — the first foreign national to
  join it.
- **Also today.** AI stock sell-off pushes the Nasdaq near bear market;
  North Korea's Kim calls for wider deployment of tactical nuclear
  weapons; Duran Duran guitarist Andy Taylor dies at 65; Jennifer
  Barreto wins Miss Universe 2026; Liverpool beat Club Brugge 3-0 in
  the Champions League; the Macy's Thanksgiving Day Parade is postponed
  for the first time ever.

## How it works

`main.py` draws the whole front page with the Python standard library
only — a hand-built 5x7 bitmap font, a manual RGB pixel buffer, and a
PNG encoder built on `struct` + `zlib` — and writes `/output/entry.png`,
a 1024x1024 PNG. The drawing is deterministic: two runs write identical
bytes. No network, no clock, no randomness, no external packages
(the image grader has no Pillow, so the first version was rewritten
from scratch without it).

Run it locally with `python3 main.py` (writes `/output/entry.png`).
