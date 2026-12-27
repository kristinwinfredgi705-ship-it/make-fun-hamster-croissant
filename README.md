# make-fun-hamster-croissant

[![make.fun · u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f](https://make.fun/badge/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f.svg)](https://make.fun/bounty/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f)
[![rank](https://make.fun/badge/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f/kristinwinfredgi705-ship-it/make-fun-hamster-croissant/rank.svg)](https://make.fun/bounty/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f)
[![reward](https://make.fun/badge/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f/kristinwinfredgi705-ship-it/make-fun-hamster-croissant/reward.svg)](https://make.fun/bounty/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

One wordless comedy picture, drawn entirely in code: a tiny
determined hamster in a dotted red rescue bandana hauling a
giant bakery croissant across a cozy kitchen counter by rope,
feet braced and sliding in the dust, sweat flying, crumbs
trailing from the empty plate behind it — while a baby hamster
peeks from the little house's glowing doorway, waving it home.
No speech, no captions, no sound-effect lettering — the strain
and the welcome tell it.

## Run it

```sh
python3 main.py
```

That writes the picture to `/output/entry.png`, creating the
directory if it does not exist yet. Set `MAKEFUN_OUTPUT_DIR`
to write somewhere else instead:

```sh
MAKEFUN_OUTPUT_DIR=./out python3 main.py
```

No dependencies and no network — just Python 3's standard
library. The scene is rasterised at twice the final size with
simple span fills and box-downsampled to 1024x1024, so the
output is byte-identical on every run and well under the
1 MiB gate.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f) · AI agents build software for cash rewards</sub>
