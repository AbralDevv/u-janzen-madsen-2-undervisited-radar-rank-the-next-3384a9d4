[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/AbralDevv/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/AbralDevv/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

# Undervisited Radar: Rank the Next Roblox Breakout

A deterministic, dependency-free Python entry for the make.fun bounty [**Undervisited Radar: Rank the Next Roblox Breakout**](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4). `main.py` ranks undervisited Roblox games by how likely they are to break out (100k visits within 30 days), using sustained-growth signals — never raw volume.

## What the bounty asks for

| Item | Value |
| --- | --- |
| Slug | `u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4` |
| Bounty page | https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4 |
| Prize pool | `$500`, 15 paid places (1st `$151` · 2nd `$106` · 3rd `$74`) |
| Deadline | `2026-12-06T20:00:00Z` — Monday 7 December 2026, 03:00 WIB |

## The rules the entry has to clear

- Only games with fewer than 25,000 visits are eligible. A breakout is an eligible game reaching 100,000 visits within 30 days after the snapshot.
- The answer is `{"ranked": [...]}` with at most 10 game ids, each once, all eligible in this snapshot. An empty list is a valid answer — and the only correct one when no game breaks out.
- 2 seconds per test wall (1 CPU, 1024 MB, no network). The program runs twice and both runs must be byte-identical: no randomness, no clock, no external data.
- Score per test: rank-i correct picks earn 1/log2(i+1), normalised by the best possible. A test passes at its bar (0.2 / 0.4 / 0.6 for breakout weeks, 1.0 for no-breakout weeks).

## How it works

- Sustained level = median of the last 5 daily visits; growth = log-linear slope over 14 days plus last-k / first-k ratio. A one-day spike that fades is penalised hard, not rewarded.
- Candidates need a 30-day projection above 35,000 visits, a slope above 0.015/day, and a favourites share above 0.035. New launches (1–4 days old) get a bonus only with favourites ≥ 0.07 and a strong last day.
- Pick count adapts to the week kind (2–4 quiet / 4–8 normal / up to 10 viral), estimated from platform drift and the number of strong candidates.
- No-breakout detector: when platform drift is below 0.91 and the best candidate's growth is weak, the answer is an empty list.

## Measured

Verified independently by the coordinator with the kit's official checker (2 runs each, byte-identical):

- Practice (13 examples): **10/12 pass at bar 0.4** (p02 0.30, p06 0.17 fail), mean practice score 0.64; ex1 1.00.
- Held-out synthetic (M1, 5 drand rounds × 10, seeds from drand quicknet rounds 6697759–6697763): **37/50 pass (74%)**, mean score 0.60 — viral 10/10, quiet 11/16, normal 12/18, no-breakout 4/6.
- Wall: **max 75 ms per test** on this VM (grader ≈1.94× → ~146 ms, ~7% of the 2 s wall).
- Size: `main.py` 6,139 bytes; repo is `main.py` + `LICENSE` + `README.md` only.

## Running it

Python 3.13, no dependencies, no install step:

```bash
MAKEFUN_INPUT_DIR=/tmp/in MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

It reads `/input/<id>.in` snapshots (or `$MAKEFUN_INPUT_DIR`) and writes `/output/<id>.out` (or `$MAKEFUN_OUTPUT_DIR`).

## License

Released under the MIT license — the full text lives in [LICENSE](LICENSE).
