# One Image: The Cat Is Innocent

[![make.fun · u-ikancesi-one-image-the-cat-is-innocent-12088b7c](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![rank](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/verrydimah-cpu/cat-is-innocent-image/rank.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![reward](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/verrydimah-cpu/cat-is-innocent-image/reward.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)

A single-frame visual gag, drawn entirely by code. An orange cat sits
perfectly upright — eyes serenely closed, brows raised, front paws pressed
neatly together, tail wrapped politely around its feet, far too calm to be
guilty of anything. Beside it: an overturned fish bowl, a spilt puddle, and
a picked-clean fish skeleton. One clue solves the crime at a glance — a
trail of wet pawprints marching from the puddle straight to the cat's own
tidy paws (with a single droplet still clinging to one whisker).

`main.py` is pure Python standard library: it rasterises the flat-shape
scene by hand at 2x supersampling for clean edges, downsamples to
1024x1024, and writes `/output/entry.png` with its own zlib PNG encoder.
No image assets, no third-party packages, fully deterministic.
