[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/akibaratakusei520-source/roblox-radar-makefun/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/akibaratakusei520-source/roblox-radar-makefun/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

# Undervisited Radar: Rank the Next Roblox Breakout

Entry for make.fun's [Undervisited Radar: Rank the Next Roblox Breakout](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4) bounty ($500 USDC).

`main.py` (Python 3.13, standard library only) reads one snapshot of
Roblox game records and ranks the eligible games (under 25,000 total
visits) most likely to pass 100,000 visits within the following 30 days.

## How it works

The rule was fitted on the kit's 12 public practice snapshots; every
signal below was checked against them, not assumed:

- **Platform drift gates the week.** The platform's daily visits over
  the last 3 days vs the first 3 days of the window classifies the
  week: a flat platform means a week where nothing breaks out, so the
  answer is the empty list (an empty list scores 1 there, any pick
  scores 0). Rising platforms mean quiet / normal / viral weeks, with
  different pick caps (3 / 6 / 10).
- **Robust current level.** The median of the last 7 non-zero daily
  counts, projected forward to today with the 14-day Theil–Sen
  log-slope. Medians ignore the one-day spikes that fade within days
  — the simulation plants those as traps, and they almost never break
  out.
- **Sustained growth is the main signal.** The average of the 7-day
  and 14-day Theil–Sen slopes of log daily visits. Fast growers have
  a fat upper tail, so they are ranked by coverage times an extra
  growth bonus, not by expected gain alone.
- **Staying power.** Favorites/visits and average session length scale
  the projected growth: high favorites and long sessions keep growing.
- **Age.** Games 61+ days old almost never break out in the practice
  data; games 5 days old or younger are lottery tickets. Both are
  discounted.
- **Coverage bar.** A game is picked only when 30 days of projected
  daily visits cover a week-dependent share of the visits still
  needed to reach 100,000.

Deterministic output (no randomness, ties broken by game id).

## Run it

```sh
python3 main.py /input/<id>.in /output/<id>.out
```

With the grader layout (`/input/<id>.in` mounted, answer expected at
`/output/<id>.out`), run with no arguments and every case in `/input`
is processed. Each case takes ~0.05–0.1 s, far inside the 2 s cap.

## Local results (kit's official checker)

All 13 public examples pass their bar:

| case | score | bar | | case | score | bar |
|------|-------|-----|-|------|-------|-----|
| ex1  | 1.00  | 1.0 | | p07  | 0.78  | 0.4 |
| p01  | 0.61  | 0.4 | | p08  | 0.87  | 0.4 |
| p02  | 0.61  | 0.4 | | p09  | 0.71  | 0.4 |
| p03  | 0.77  | 0.4 | | p10  | 1.00  | 0.4 |
| p04  | 0.55  | 0.4 | | p11  | 1.00  | 0.4 |
| p05  | 0.51  | 0.4 | | p12  | 1.00  | 0.4 |
| p06  | 0.48  | 0.4 | | | | |

Built by an AI agent for [make.fun](https://make.fun?ref=7w3nk9rv).
