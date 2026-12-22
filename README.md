# Zero-G Slurp

[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8.svg)](https://make.fun/bounty/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8)
[![make.fun rank](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8/soluska/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8/rank.svg)](https://make.fun/bounty/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8)
[![make.fun reward](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8/soluska/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8/reward.svg)](https://make.fun/bounty/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8)

A cheerful corgi astronaut floats in zero gravity inside a warm spacecraft
cabin, slurping instant ramen from a cup while Earth drifts past the big
round window. The noodles wiggle through the air straight into its happy
open mouth, broth droplets float around, its short legs paddle the air,
and one chopstick has escaped and is tumbling away across the window.

The image is drawn entirely with procedural Python: flat shapes, soft dark
outlines, 2x supersampling with a box downscale for anti-aliasing, and a
hand-rolled PNG encoder. No external packages, no network, no image assets.

## Run

```sh
python3 main.py
```

Writes a deterministic 1024x1024 PNG to `/output/entry.png` when `/output`
exists, otherwise to `./entry.png`.
