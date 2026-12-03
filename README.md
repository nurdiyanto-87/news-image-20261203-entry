# One Day, One Image — Thursday 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/nurdiyanto-87/news-image-20261203-entry/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/nurdiyanto-87/news-image-20261203-entry/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A newspaper front page that sums up **Thursday 3 December 2026** in a single
image — four stories from four regions, drawn entirely in code.

## The four stories

1. **Kim in Beijing** — North Korean leader Kim Jong Un arrives in Beijing
   for his first state visit to China in fifteen years and meets President
   Xi Jinping. *Sources: Jagran Josh, 3 Dec 2026; The Times of India /
   Education Times, 3 Dec 2026.*
2. **Buffett dead at 96** — Warren Buffett, the "Oracle of Omaha" who built
   Berkshire Hathaway over six decades, dies aged 96. Announced Tuesday
   1 December; tributes dominate the front pages of 3 December.
   *Sources: CNN, Wall Street Journal, USA Today, 1–3 Dec 2026.*
3. **Parliament grows** — India's Lok Sabha passes the Delimitation Bill
   with 363 votes, raising parliamentary seats to 850 with a 33% quota
   for women. *Sources: Jagran Josh, 3 Dec 2026; Education Times,
   3 Dec 2026.*
4. **224 dead off Mauritania** — A migrant boat sailing from Bargny,
   Senegal towards Europe capsizes off Nouadhibou, Mauritania. At least
   224 people die; 171 survive. The boat capsized 1 December; the
   confirmed toll of 224 is reported 2–3 December.
   *Sources: BBC, Reuters, IOM / UN News, 2–3 Dec 2026.*

## How it works

`main.py` is Python 3 pure standard library — no pip, no PIL. It draws a
1024×1024 newspaper front page (masthead, date line, four stories with
hand-drawn icons) using a hand-written 5×7 bitmap font and a hand-written
PNG encoder (zlib + struct chunks). Output is deterministic: two runs
produce byte-identical PNGs.

```sh
python3 main.py
```

Writes `entry.png` to `$MAKEFUN_OUTPUT_DIR` (or `/output` if unset).

## License

MIT — see [LICENSE](LICENSE).

<sub>Entered on [make.fun](https://make.fun/?ref=9ydfnnbk&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards</sub>
