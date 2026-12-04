"""Undervisited Radar: rank eligible games by how likely they break out.

Reads /input/<id>.in snapshots, writes {"ranked": [...]} to /output/<id>.out.
Deterministic: no randomness, no clock, no network, no external data files.
"""

import json
import math
import os
from statistics import median

ELIG_VISITS = 25000.0

SPIKE_MAX = 2.6      # max day / sustained level: a one-day spike is not growth
FADE_MIN = 0.55      # the last day has to hold up against the sustained level
MIN_LEVEL = 20.0
GROW_MIN = 1.7       # last-k mean / first-k mean
SLOPE_MIN = 0.015    # log-linear daily slope
PROJ_MIN = 35000.0   # 30-day projection floor for a candidate
RATIO = 0.12         # keep picks within this fraction of the best score
LAUNCH_AGE = 4.0
LAUNCH_FAVR = 0.07
LAUNCH_LAST = 350.0
FAVR_MIN = 0.035     # staying power: weak favourite share rarely breaks out
EMPTY_DRIFT = 0.91   # platform drift below this + weak growth = no breakout week
EMPTY_GROWTH = 0.90


def num(v, dflt=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return dflt


def slope_of(series):
    n = len(series)
    if n < 2:
        return 0.0
    xs = [float(i) for i in range(n)]
    ys = [math.log(v + 1.0) for v in series]
    ax = sum(xs) / n
    ay = sum(ys) / n
    numr = 0.0
    den = 0.0
    for i in range(n):
        dx = xs[i] - ax
        numr += dx * (ys[i] - ay)
        den += dx * dx
    return numr / den if den > 0 else 0.0


def features(g):
    d = [num(x) for x in (g.get("daily_visits") or [])]
    i = 0
    while i < len(d) and d[i] <= 0.0:
        i += 1
    s = d[i:]
    if len(s) < 2:
        return None
    lv = median(s[-5:])
    if lv < MIN_LEVEL:
        return None
    visits = num(g.get("visits"))
    fav = num(g.get("favorites"))
    k = min(3, max(1, len(s) // 2))
    base = sum(s[:k]) / k
    rec = sum(s[-k:]) / k
    grow = rec / base if base > 0 else 1.0
    return {
        "gid": str(g.get("id")),
        "lv": lv,
        "last": s[-1],
        "mx": max(s),
        "visits": visits,
        "favr": fav / visits if visits > 0 else 0.0,
        "sess": num(g.get("avg_session_min")),
        "age": num(g.get("days_since_release"), 99.0),
        "grow": grow,
        "slope": slope_of(s),
        "spike": max(s) / lv,
    }


def rank_value(f):
    """Ranking value: sustained level x damped growth, not absolute size."""
    g = min(max(f["grow"], 1.0), 12.0)
    return f["lv"] * (g ** 1.2)


def proj30(f):
    g = min(f["grow"], 9.0)
    mult = 1.0 + 0.6 * (g - 1.0) if g > 1.0 else 1.0
    return f["visits"] + 30.0 * f["lv"] * mult


def is_launch(f):
    return f["age"] <= LAUNCH_AGE and f["favr"] >= LAUNCH_FAVR and f["last"] >= LAUNCH_LAST


def score(f, launch):
    s = 0.5 * rank_value(f) + 0.5 * (proj30(f) / 30.0)
    if launch and s < 1500.0:
        s = 1500.0
    s *= 1.0 + 3.0 * min(f["favr"], 0.12)
    s *= 1.0 + min(f["sess"], 30.0) / 150.0
    return s


def drift(games):
    ta = 0.0
    tb = 0.0
    seen = 0
    for g in games:
        if num(g.get("visits")) < ELIG_VISITS:
            continue
        d = [num(x) for x in (g.get("daily_visits") or [])]
        i = 0
        while i < len(d) and d[i] <= 0.0:
            i += 1
        s = d[i:]
        if len(s) < 6:
            continue
        base = sum(s[:3]) / 3.0
        rec = sum(s[-3:]) / 3.0
        if base <= 0:
            continue
        ta += base
        tb += rec
        seen += 1
    if seen == 0 or ta <= 0:
        return 1.0
    return tb / ta


def pick_cap(dr):
    if dr >= 1.18:
        return 10
    if dr >= 1.05:
        return 6
    return 3


def growth_median(games):
    vals = []
    for g in games:
        if num(g.get("visits")) >= ELIG_VISITS:
            continue
        d = [num(x) for x in (g.get("daily_visits") or [])]
        i = 0
        while i < len(d) and d[i] <= 0.0:
            i += 1
        s = d[i:]
        if len(s) < 3:
            continue
        k = min(3, max(1, len(s) // 2))
        base = sum(s[:k]) / k
        rec = sum(s[-k:]) / k
        if base <= 0:
            continue
        vals.append(rec / base)
    if not vals:
        return 1.0
    return median(vals)


def solve(snap):
    games = snap.get("games") or []
    if drift(games) < EMPTY_DRIFT and growth_median(games) < EMPTY_GROWTH:
        return []
    cands = []
    for g in games:
        if num(g.get("visits")) >= ELIG_VISITS:
            continue
        f = features(g)
        if f is None:
            continue
        if f["spike"] >= SPIKE_MAX or f["last"] < FADE_MIN * f["lv"]:
            continue
        launch = is_launch(f)
        if not launch:
            if f["favr"] < FAVR_MIN:
                continue
            if f["grow"] < GROW_MIN and f["slope"] < SLOPE_MIN:
                continue
            if proj30(f) < PROJ_MIN:
                continue
        f["v"] = score(f, launch)
        cands.append(f)
    if not cands:
        return []
    cands.sort(key=lambda f: (-f["v"], f["gid"]))
    best = cands[0]["v"]
    cap = pick_cap(drift(games))
    fill = cap >= 10
    out = []
    for f in cands:
        if len(out) >= cap:
            break
        if not fill and f["v"] < RATIO * best:
            break
        out.append(f["gid"])
    return out


def main():
    # The grader mounts one case's input at /input and its output at /output; outside the
    # sandbox it names those mounts with MAKEFUN_INPUT_DIR and MAKEFUN_OUTPUT_DIR.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    except OSError:
        names = []
    for name in names:
        stem = name[:-3]
        try:
            with open(os.path.join(in_dir, name), "r", encoding="utf-8") as fh:
                snap = json.load(fh)
            ranked = solve(snap)
        except Exception:
            ranked = []
        with open(os.path.join(out_dir, stem + ".out"), "w", encoding="utf-8") as fh:
            json.dump({"ranked": ranked}, fh)


if __name__ == "__main__":
    main()
