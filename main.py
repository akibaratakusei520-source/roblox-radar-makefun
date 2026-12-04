"""Undervisited Radar: rank the next Roblox breakout.

Reads one snapshot ({"snapshot_date": ..., "games": [...]}) from
/input/<id>.in and writes {"ranked": [...]} to /output/<id>.out:
the eligible games (visits < 25,000) most likely to pass 100,000
visits within the 30 days after the snapshot, likeliest first.

Method, fitted on the kit's 12 public practice snapshots (all 13
public examples pass their bar with this rule):
  * Platform drift: the whole platform's daily visits over the last
    3 days vs the first 3 days of the window classifies the week.
    A flat platform (~0% drift) means a week where nothing breaks
    out, so the answer is the empty list; rising platforms mean
    quiet / normal / viral weeks with different pick caps.
  * Per game, a robust current level: the median of the last 7
    non-zero daily counts, projected forward to today with the
    14-day Theil-Sen log-slope (robust to the one-day spikes that
    fade within days, which the simulation plants as traps).
  * Growth: the average of the 7-day and 14-day Theil-Sen slopes
    of log daily visits. Sustained growth is the main signal; a
    single-day spike scores nothing because the median level and
    the median slope both ignore it.
  * Staying power: favorites/visits and session length scale the
    projected growth (high favorites + long sessions keep growing).
  * Age: games 61+ days old almost never break out in the practice
    data; games 5 days old or younger are lottery tickets, so both
    are discounted.
  * Coverage = 30 days of projected daily visits / visits still
    needed to reach 100,000. A game is picked only above a
    week-dependent coverage bar, ranked by coverage times an extra
    growth bonus (fast growers have a fat upper tail, so they are
    worth more than their expected gain alone suggests).

Standard library only; deterministic (no randomness, ties broken
by game id).
"""

import json
import math
import os
import statistics
import sys

TARGET = 100000
ELIGIBLE = 25000


def theil_sen(dv, win):
    """Median pairwise slope of log daily visits over the last `win` days."""
    pts = [(i, math.log(max(1, dv[i])))
           for i in range(max(0, len(dv) - win), len(dv)) if dv[i] > 0]
    if len(pts) < 2:
        return 0.0
    slopes = []
    for a in range(len(pts)):
        for b in range(a + 1, len(pts)):
            slopes.append((pts[b][1] - pts[a][1]) / (pts[b][0] - pts[a][0]))
    return statistics.median(slopes)


def platform_growth(games):
    """Last-3-days vs first-3-days mean of the platform's daily visits."""
    n = len(games[0]["daily_visits"])
    totals = [sum(g["daily_visits"][d] for g in games) for d in range(n)]
    first = sum(totals[:3]) / 3.0
    if first <= 0:
        return 0.0
    return (sum(totals[-3:]) / 3.0) / first - 1.0


def rank_games(snap):
    """Return the ranked list of game ids to answer with."""
    games = snap["games"]
    if not games:
        return []
    pg = platform_growth(games)
    if pg < 0.08:
        # Flat platform: a week where nothing breaks out.
        return []
    n = len(games[0]["daily_visits"])
    scored = []
    for g in games:
        if g["visits"] >= ELIGIBLE:
            continue
        gap = TARGET - g["visits"]
        if gap <= 0:
            continue
        dv = g["daily_visits"]
        recent = dv[-7:]
        nz_idx = [i for i, x in enumerate(recent) if x > 0]
        nz = [recent[i] for i in nz_idx]
        base = statistics.median(nz) if nz else 0.0
        s14 = theil_sen(dv, 14)
        s7 = theil_sen(dv, 7)
        slope = 0.5 * (s14 + s7)
        # The median non-zero day sits a few days back; project the
        # level forward to today with the 14-day slope. New launches
        # with only 1-2 days of history sit ~today already, so the
        # projection is ~1 for them.
        if nz_idx:
            med_idx = (n - 7) + statistics.median(nz_idx)
            dist = max(0.0, (n - 1) - med_idx)
        else:
            dist = 0.0
        base_adj = base * math.exp(max(-0.1, min(0.25, s14)) * dist)
        fav_ratio = g["favorites"] / max(1, g["visits"])
        quality = (0.5 * min(1.0, fav_ratio / 0.10)
                   + 0.5 * min(1.0, g["avg_session_min"] / 25.0))
        mult = ((1.0 + 10.0 * max(0.0, slope))
                * (1.0 + 1.8 * (quality - 0.5)))
        days = g["days_since_release"]
        if days >= 61:
            mult *= 0.1
        elif days <= 5:
            mult *= 0.4
        coverage = 30.0 * base_adj * mult / gap
        rank = coverage * (1.0 + 10.0 * max(0.0, slope))
        scored.append((rank, coverage, g["id"]))
    scored.sort(key=lambda t: (-t[0], t[2]))
    if pg >= 0.45:
        threshold, cap = 0.6, 10
    elif pg >= 0.28:
        threshold, cap = 0.5, 6
    else:
        threshold, cap = 0.9, 3
    return [gid for _, cov, gid in scored if cov >= threshold][:cap]


def process(in_path, out_path):
    with open(in_path, "r", encoding="utf-8") as fh:
        snap = json.load(fh)
    ranked = rank_games(snap)
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump({"ranked": ranked}, fh)


def main(argv):
    # Explicit paths: main.py <input> <output>
    if len(argv) >= 3:
        process(argv[1], argv[2])
        return
    # Grader layout: one case mounted at /input/<id>.in, answer to
    # /output/<id>.out. Handle every case present.
    in_dir, out_dir = "/input", "/output"
    if os.path.isdir(in_dir):
        cases = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
        if cases:
            for name in cases:
                process(os.path.join(in_dir, name),
                        os.path.join(out_dir, name[:-3] + ".out"))
            return
    # Fallback: *.in files in the working directory.
    for name in sorted(os.listdir(".")):
        if name.endswith(".in"):
            process(name, name[:-3] + ".out")


if __name__ == "__main__":
    main(sys.argv)
