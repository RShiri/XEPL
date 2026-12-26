# XEPL: Premier League match analytics

Multi-source analytics for the **English Premier League**: a standings + results dashboard, an
xG efficiency lab, a per-match "Match Centre" (shot/pass/dribble maps, all-goals reconstruction),
a player leaderboard, and a Poisson **season projection** (title / European / relegation odds).
Cloned from the La Liga (XLALIGA) system; shares the same `xg_core/` model.

**In it:** four complete seasons, 2022/23 to 2025/26, 380 matches each, and 2026/27 in progress: 160 of 380 played
(24 December 2026). Every played match has its shots, passes and xG: 1,680 in all.

**The site is [RSoccer](https://rshiri.github.io/RSoccer/epl/)**, one site for seven competitions, which imports what this repository
builds. The first version of the site, with the Premier League alone, is still in `epl_dashboard/index.html`; new pages and design changes go to RSoccer.

## How it works
Two data layers:
1. **Schedule spine (token-free):** `epl/build_schedule.py` sweeps FotMob's public feed for the
   Premier League (league 47) → `epl/schedules/SCHEDULE_<season>.json` with every fixture's real
   score + matchday. Drives **standings, results, fixtures and projection** — no browser needed.
2. **Rich per-match layer:** `epl/run_match.py` / `epl/backfill.py` deep-scrape individual games
   (FotMob + WhoScored + Understat) into `epl/matches/<season>/<id>.json`, adding xG, shot/pass/
   dribble maps and player stats. The dashboard degrades gracefully — a match shows its
   result/table contribution immediately, its rich views once deep-scraped.

## Quick start
```bash
pip install -r requirements.txt
py epl/build_schedule.py --season 2026-27     # real results (token-free)
py epl/download_crests.py                      # club badges
py epl_dashboard/build_data.py                 # build the dashboard data
py -m http.server 8778                         # → http://localhost:8778/epl_dashboard/index.html
```
Rich per-match data — the workhorse is the WhoScored crawler (needs Chrome; ~1h/season, resumable):
```bash
py epl/scrape_whoscored.py --season 2026-27     # scrape every match's events
py epl_dashboard/build_match_details.py && py epl_dashboard/build_players.py \
  && py epl_dashboard/build_database.py && py epl_dashboard/build_shots.py \
  && py epl_dashboard/build_player_lab.py && py epl_dashboard/build_data.py
git add -A && git commit -m "refresh data" && git push
```

## European zones (season-aware)
UCL cut is **top 5** for 2024/25 & 2025/26 (England's coefficient-earned fifth CL place), **top 4**
for 2022/23 & 2023/24; then Europa, Conference play-off, bottom 3 relegation. Encoded in
`epl_dashboard/app.js` `zoneOf()`/`uclSpots()` and the projection Monte-Carlo.

## Tests
```bash
pip install numpy pandas pytest
python -m pytest -q tests
```
69 tests of the assist and shot rules, the xG model, the builders and the data that ships. They run on GitHub on every push to
`main` and every pull request.

## Layout
`epl/` pipeline · `epl_dashboard/` static site + builders · `epl_png/` published PNGs ·
`team_logos/epl/` crests · `xg_core/` shared xG/xA model.
