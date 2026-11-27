# news-image-20261126

[![news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/wizzy-bounty/news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/wizzy-bounty/news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126)

One image summarising world news from **Thursday 26 November 2026**: a dated
masthead, a world map whose numbered pins match 16 illustrated stories, 20
further one-line stories, and a date-check box listing nearby stories left
out because they belong to other days.

Every story carries a region tag, a certainty badge (CONFIRMED, REPORTED,
or an attributed claim such as COALITION SAYS), a specific figure, and a
source. Nothing is presented as verified beyond its named source.

## Run

```sh
python3 main.py
```

Writes `entry.png` (1024x1024) to `$MAKEFUN_OUTPUT_DIR` (default `/output`).
Standard library only, no network, deterministic output.

## Sources

Reuters reporting dated 26 November 2026 for the illustrated stories unless
noted in the image footer; AFP for the coalition item in the one-line list.
