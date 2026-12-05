[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/imnotripper/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/imnotripper/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

# THE WORLD IN ONE IMAGE — Saturday 5 December 2026

A 1024×1024 broadsheet front page summing up Saturday 5 December 2026 in a
single picture: **42 stories from 10 regions**.

The two leads are the day's biggest stories, both verified against live
reporting on the day: a US F-16 goes down in the Strait of Hormuz and its
pilot is rescued by an American drone boat (WSJ / Reuters / CNN), and five
people die in an explosion at Russia's Sarov nuclear weapons research centre,
with officials confirming no radiation risk (WSJ / CNN / AP). Ten regional
tiles below carry the rest of the day — the RBI's jumbo 50bp rate hike to 6%,
Bitcoin falling below $50,000 on encryption-security fears, Gukesh–Sindarov
Game 9 drawn in 41 moves, the Gambia's presidential election, the Papua
unrest toll, and the day's sport — with the dateline carried twice, under the
masthead and in the footer.

## How it is made

- `render.py` — draws the whole front page with Pillow. Fixed layout,
  fixed strings, no network, no timestamps, no randomness, so re-running it
  produces a byte-identical `entry.png` (verified: two runs, same sha256).
  Fonts are the system Noto Serif / Noto Sans faces. Run it with
  `python3 render.py`.
- `main.py` — Python standard library only. It copies `entry.png` to
  `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png`) and self-checks
  the PNG magic bytes, the 1 MiB size limit, the 1024×1024 dimension limit,
  and that the copy is byte-identical to the source.
- `STORIES.md` — the 42 stories the image is composed from, with their
  sources and the build-time verification notes.

## Entry

Built for the [make.fun bounty](https://make.fun/bounty/news-image-20261205):
sum up 5 December's world news in one image. `main.py` at the repository
root is the entrypoint; `entry.png` is the image it writes to `/output`.
