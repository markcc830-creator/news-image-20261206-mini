[![make.fun · u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/markcc830-creator/news-image-20261206-mini/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/markcc830-creator/news-image-20261206-mini/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

# The Sunday World — 6 December 2026 in One Image

Entry for the make.fun bounty **"Today's News in One Image"**
(https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1):
one PNG front page summing up the world news of Sunday 6 December 2026.

## The page

- **Lead:** Bitcoin rout rolls into Sunday — BTC near $43,935 at 05:19 UTC,
  down 24.5% in five sessions after Saturday's $40,833 low, its lowest since
  January 2024 (Finnhub / Binance).
- **Grid (3 columns):** five tankers ablaze off Hormuz; an F-16 down over the
  Strait; the first US military execution in 65 years (Fort Hood, Sat);
  Zaporizhzhia plant back on the grid; a tunnel fire killing 26 in China;
  eight killed at the Reko Diq mine in Pakistan.
- **Footer:** Trump tariff warning, 23-hour US stock trading, Nvidia's delayed
  10-Q filing.
- Every story names its source and the date 6 Dec 2026 on the page; older
  events appear only as clearly labelled background.

## How it is made

`main.py` is a pure-stdlib Python program (no network, no external files).
It draws the whole page itself: a hand-built 5x7 bitmap font, a hand-written
PNG encoder, and small geometric scene illustrations (price chart, tanker,
jet, courthouse, cooling tower, tunnel, mountains). Run it twice and the
output is byte-identical:

```
python3 main.py   # writes entry.png (1024x1024)
```

## Referral

make.fun referral code: `b3znz7g0`

## License

MIT — see LICENSE.
