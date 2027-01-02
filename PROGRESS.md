# PROGRESS — XEPL

Running log of the Premier League pipeline: every scrape, every platform change, and the lessons
behind both. Newest entries first in each section.

Sister project: **[XLALIGA](https://github.com/RShiri/XLALIGA)** keeps the same journal at its own
`PROGRESS.md`. The two codebases are twins — a lesson learned in one is nearly always true in the
other, so when you add an entry here, consider adding it there too.

## Platform updates & changes

<!-- progress:platform -->
- **2027-01-02** — Weekly update (2026-27): schedule rc=0, backfill rc=0, took 517s, committed and pushed
- **2026-12-31** — Weekly update (2026-27): schedule rc=0, backfill rc=0, took 912s, committed and pushed
- **2026-12-30** — Weekly update (2026-27): schedule rc=0, backfill rc=0, took 578s, committed and pushed
- **2026-12-28** — Weekly update (2026-27): schedule rc=0, backfill rc=0, took 611s, committed and pushed
- **2026-12-27** — Weekly update (2026-27): schedule rc=0, backfill rc=0, took 967s, committed and pushed
- **2026-12-22** — Weekly update (2026-27): schedule rc=0, backfill rc=0, took 411s, committed and pushed
- **2026-12-21** — Weekly update (2026-27): schedule rc=0, backfill rc=0, pushed=True, took 37s
- **2026-12-12** — Weekly update (2026-27): schedule rc=0, backfill rc=0, pushed=True, took 1247s
- **2026-12-12** — Weekly update (2026-27): schedule rc=0, backfill rc=0, pushed=True, took 1332s
- **2026-12-11** — Weekly update (2026-27): schedule rc=0, backfill rc=0, pushed=True, took 40s
- **2026-12-08** — Weekly update (2026-27): schedule rc=0, backfill rc=0, pushed=True, took 28s
- **2026-12-08** — Weekly update (2026-27): schedule rc=0, backfill rc=0, pushed=True, took 3733s
- **2026-12-08** — Weekly update (2026-27): schedule rc=0, backfill rc=0, pushed=True, took 94s
- **2026-12-04** — Weekly update (2026-27): schedule rc=0, backfill rc=0, pushed=True, took 96s
- **2026-11-24** — Weekly update (2026-27): schedule rc=0, backfill rc=0, pushed=True, took 1932s
- **2026-11-17** — Weekly update (2026-27): schedule rc=0, backfill rc=0, pushed=True, took 5737s
- **2026-11-10** — Weekly update (2026-27): schedule rc=0, backfill rc=0, pushed=True, took 97s
- **2026-11-09** — Weekly update (2026-27): schedule rc=0, backfill rc=0, pushed=True, took 29965s
- **2026-10-13** — Pipeline hardening so fewer matches fall back to FotMob alone, and the ones that do keep more: (1) `whoscored_search_match_id` now matches every short form WhoScored uses (`_ws_team_keys`: leeds, brighton, tottenham, hull, bournemouth...) — the full-name-only key is why all 9 FotMob-only 2026-27 matches missed WhoScored; (2) ported XLALIGA's connection-reset handling (`_new_ws_driver`, 3-attempt `whoscored_fetch_match`, per-stage retry in the search); (3) FotMob fallback shots now keep blocked/post outcomes, own goals, stoppage minutes, goal-mouth Y and FotMob's own per-shot fields (`_fotmob`); (4) weekly_update.py runs backfill with `--redo-partial` so partial matches are retried every week, and repair_fotmob_shots.py `--rebuild`.
- **2026-10-13** — Fixed FotMob-only shot coordinates in epl/scraper.py `_parse_fotmob_shots`: dropped the away-side flip (FotMob is already attacking-perspective; XLALIGA removed the same flip 2026-09-13), added the missing metres -> 0-100 rescale (x/105, y/68), and mapped headers/corners/set pieces/free kicks/fast breaks to WhoScored qualifiers (headers used to become LeftFoot). The 9 FotMob-only 2026-27 matches had away xG ~0.02 each; offline re-score of their shots gives r 0.76 vs FotMob team xG (was -0.13). New epl/repair_fotmob_shots.py converts already-saved files once (marker `_fotmob_coords`); weekly_update.py runs it before backfill. Still ~30% under FotMob on those matches: FotMob's shotmap carries no big-chance tag.
- **2026-10-13** — Weekly update (2026-27): schedule rc=0, backfill rc=0, pushed=True, took 1633s
- **2026-09-15** — Shipped xT (per-90, progressive-only) and integrated xgot_core into build_match_details.py/build_players.py, mirroring XLALIGA. Verified live: Bruno Fernandes tops xT-added, Donnarumma tops goals-prevented.
- **2026-09-15** — Mirrored XLALIGA's goalkeeper goals-prevented, progressive passes/carries, and PPDA (PLAN_new_models.md items 2-4) -- same implementation, see XLALIGA's PROGRESS.md for rationale.
- **2026-09-15** — Added FotMob per-shot xG/xGOT capture (_fotmob_shot_xg_list) to epl/scraper.py, mirroring XLALIGA (added there 2026-09-14); backfilled across all raw matches. Feeds XG V3's new xgot_core model as a market anchor (corr 0.893 vs FotMob's own xGOT); not yet consumed by anything in epl_dashboard itself.
- **2026-09-15** — Added player headshot photos: FotMob player id captured per lineup (_fotmob_player_ids, scraper.py), matched to WhoScored-keyed player records by team+surname in build_players.py (Players table) and build_match_details.py (Match Centre lineups); backfilled across all ~1559 already-scraped matches via a one-off HTTP re-fetch (epl/backfill_fotmob_player_ids.py). 98% of players matched a photo.
- **2026-09-15** — Reconciled two independent parallel sessions' work into one branch (claude/xepl-reconcile-parity), off origin/main
  Two sessions both brought XEPL to feature parity with XLALIGA on 2026-09-14 without knowing about each other. origin/main (merged PR) had the polished purple-accent design, the data/ split-bundle architecture, a new 23-feature xg_core_v3 model, and better engineering in build_data.py (WhoScored-authoritative score fix for FotMob's 0-0 glitch) and build_schedule.py (majority-vote team-name canonicalisation) -- but its underlying epl/matches/ raw scrape was stale/incomplete (2025-26 only 149/380, and ALL seasons showed 0 xG once checked, apparently because the v3 model was integrated but never run against a complete raw corpus). The other local branch (claude/scrape-24-25-season-xepl, same commit as local main, never pushed) had the complete correct raw data: all 4 historical seasons 380/380 WhoScored-scraped with events, 2026-27 at 39/380 matching real-world state. Reconciliation: branched off origin/main, kept essentially all of its code as-is after verifying function-by-function it was equal-or-better than the other branch's (v3 xG model, score-authority fix, name canonicalisation all confirmed correct/superior), copied over the complete raw epl/matches/ corpus (untracked, 3.5GB) and the freshly-verified SCHEDULE_<season>.json spines from the other branch, restored one real regression (build_split.py had dropped the styles.css/app.js/match.css/match.js/match_export.js/winprob_params.js HTML cache-busting rewrite present on the other branch -- re-added it, extended to the 2 new asset files origin/main had added), then ran the full builder chain (build_match_details -> build_players -> build_shots -> build_player_lab -> build_data -> build_database -> build_split) against the combined correct data. Confirmed the other branch's hub.html/hub.css/'Switch to Premium Hub' leftover button never existed on origin/main -- nothing to remove, nothing reintroduced. Result verified live in browser: all 4 historical seasons 380/380 with xG, 2026-27 39/380 with xG, zero console errors, zero failed network requests, Match Centre opens cleanly for a 2025-26 and a 2026-27 match.
- **2026-09-03** — build_schedule.py now auto-heals hand-added placeholder schedule records: merge_matches calls a new _drop_superseded_placeholders, which drops a _placeholder:true record (negative fotmob_id) the moment a real (positive-id) record appears for the same (home, away, date) — no more relying on someone remembering to delete the 3 preview matches before the first real --full sweep.
- **2026-09-03** — Added 3 hand-verified 2026/27 matchweek-1 results to SCHEDULE_2026-27.json as a preview (Arsenal 3-0 Coventry City, Hull City 2-0 Manchester United, Newcastle United 2-2 Liverpool) plus real kit colours for the 3 promoted clubs (Coventry City, Hull City, Ipswich Town) in team_colors.py, since FotMob itself is unreachable from this sandbox but web search corroborated the results/promotions/relegations across multiple independent sources (premierleague.com, ESPN gameIds, specific scorers). The 3 schedule records use negative fotmob_id + "_placeholder": true and MUST be deleted before the first real --full sweep (see CLAUDE.md) to avoid double-counting once real positive-id records arrive.
- **2026-09-03** — Ported XLALIGA's 26/27 scraper readiness work: build_schedule.py migrated off the retired live-only FotMob XML feed to the site API (season view + day-sweep JSON, legacy XML kept as last-resort fallback), three-tier matchday reconstruction (payload round -> kickoff order -> earliest-fit packing), incremental sweeps (--full for a fresh season), --debug-day/--probe-endpoints diagnostics; scraper.py got the same endpoint migration for the live-watch day fetch, an undetected-chromedriver circuit breaker (stop retrying after the first failure), and an Understat empty-twice circuit breaker; scrape_whoscored.py isolates a fresh --user-data-dir per Chrome launch (orphaned profiles were causing connection-refused failures) and now defaults --season to the newest schedule on disk; backfill.py classifies each match none/partial/full and adds --redo-partial, plus EPL_SKIP_DASHBOARD_REFRESH so a batch rebuilds once at the end instead of once per match; git_ops.py now pushes shots.js/player_lab/ and the new data/ per-season bundles, and fixed a bug where the raw-match-JSON push glob never matched the actual matches/<season>/<id>.json path; added epl/progress_log.py (this journal, called automatically from run_match.py/scrape_whoscored.py/backfill.py), epl/check_data.py, epl/weekly_update.py + epl/register_fixture_tasks.ps1/register_weekly_task.ps1 for token-free Scheduled Task automation. Also fixed a latent bug found while porting: XLALIGA's own renderer.py has the build_split.py call sitting outside the builder-loop tuple (dead code, never runs) -- EPL's version puts it correctly last inside the loop.
- **2026-09-03** — Ported XLALIGA's `feat/dashboard-beta` work onto XEPL: (1) bug fixes — Player
  Lab event files now keyed `player_lab/<season>/<team>.js` (was already season-nested one level
  differently; restructured to match the per-season split architecture), removed the
  `document.write`/`Date.now()` cache-busting script injection in `index.html`/`match.html`, added
  a CIE76 ΔE team-colour collision guard to `match.js` `teamColours()`, added `epl/render_missing.py`
  to render+publish PNGs for bulk-scraped matches missing one; (2) "Broadcast Kinetic" design skin
  site-wide with `--accent: #a855f7` (Premier League purple, chosen instead of La Liga's lime so
  the two forks don't look identical); (3) per-season data split
  (`build_split.py` → `data/index.js` + `data/<season>.js`, wired as the last rebuild step); (4)
  in-browser PNG export (`match_export.js`, no server needed, works on GitHub Pages).
- **2026-07-07** — Wired the v3 (23-feature) xG + retrained xA into both the dashboard and the
  PNGs; added seasons 2022/23 and 2023/24 (schedule spine + rich WhoScored layer), so four full
  seasons are live (1520 match-centre pages).
- **2026-07-04** — Premier League code extracted out of XLALIGA into this standalone repo.

## Lessons — what worked / what didn't

<!-- progress:lessons -->
- ❌ **Didn't work** _data-sources_ — The 'openfootball placeholder data' lesson logged earlier today was wrong: WebSearch (unlike direct HTTP fetches, which the sandbox's egress proxy blocks for fotmob.com/espn.com/premierleague.com/wikipedia.org) reaches real, current sources and confirmed Coventry City / Hull City / Ipswich Town ARE genuinely 2026/27's three promoted clubs (replacing Burnley/West Ham/Wolves) -- the openfootball mirror I distrusted was actually right. Lesson: distrust a single unverified source, but WebSearch triangulated across 3+ independent queries is strong enough evidence to act on, even for facts past a training cutoff; don't tar every reachable data source with the same 'sandbox = untrustworthy' brush.  (2026-09-03)
- ❌ **Didn't work** _data-sources_ — openfootball's football.json mirror (raw.githubusercontent.com, reachable from this sandbox when FotMob/ESPN are blocked) returned a 2026-27 EPL fixture list with Coventry City / Hull City / Ipswich Town in it and Burnley / West Ham / Wolves missing -- three Championship-tier names replacing three established Premier League clubs, all at once. Treated as unreliable placeholder data rather than confirmed promotions; did not add any of it to team_colors.py.  (2026-09-03)
- ✅ **Worked** _scraper-port_ — Reading both sides fully before porting a scraper fix paid off: EPL's build_schedule.py/scrape_whoscored.py had already diverged from La Liga's with their own independent fixes (England ccode gating against foreign 'Premier League' leagues, id-based team-name canonicalisation, abandoned/replay dedup, extra Chrome stability flags) that a blind patch or wholesale file copy would have silently deleted. Read the current file in full before assuming a sibling fork's diff still applies cleanly.  (2026-09-03)
- ✅ **Worked** _dashboard-beta port_ — XLALIGA's `feat/dashboard-beta` diff (old La Liga →
  Broadcast Kinetic) applied to XEPL's structurally-near-identical files with `patch --fuzz=5`
  almost hunk-for-hunk (51/52 in `app.js`, 29/30 in `match.js`, 18/19 in `index.html`) since both
  repos share the same BCN/WC2026 fork lineage and file layout. Only the header/branding markup
  and the two big CSS files needed a from-scratch rewrite (too much text differs — "La Liga" vs
  "Premier League", lime vs purple, tab lists — for a text diff to apply cleanly). When porting a
  design/feature branch between sibling forks, try the literal patch first; it's far cheaper than
  reconstructing a diff's intent from prose, and tells you exactly where the forks have actually
  diverged (the hunks that fail) rather than guessing.  (2026-09-03)
- ✅ **Worked** _player_lab_ — before this pass, EPL's `build_player_lab.py` already nested by
  season one level differently (`LL_PLAYERLAB[team][season]`, one file per team covering every
  season) instead of XLALIGA's original team-only bug (`LL_PLAYERLAB[team]`, summed across
  seasons). EPL never had the cross-season stat-bloat bug XLALIGA fixed — but restructuring to
  `player_lab/<season>/<team>.js` still paid off: a team's file now ships one season's events
  instead of all four, so switching teams in Player Lab is a much smaller fetch.  (2026-09-03)

## Scrape log

<!-- progress:scrapes -->
| When | Season | Trigger | Target | Result | Took | Notes |
|---|---|---|---|---|---|---|
| 2027-01-02 09:08 | 2026-27 | backfill.py | 1 match(es) | ✅ 1 saved | 7m 59s | — |
| 2026-12-31 09:15 | 2026-27 | backfill.py | 7 match(es) | ✅ 7 saved | 14m 35s | — |
| 2026-12-30 09:09 | 2026-27 | backfill.py | 3 match(es) | ✅ 3 saved | 9m 06s | — |
| 2026-12-28 23:20 | 2026-27 | backfill.py | 3 match(es) | ✅ 3 saved | 9m 44s | — |
| 2026-12-27 09:16 | 2026-27 | backfill.py | 7 match(es) | ✅ 7 saved | 15m 35s | — |
| 2026-12-22 09:13 | 2026-27 | backfill.py | 1 match(es) | ✅ 1 saved | 6m 28s | — |
| 2026-12-21 07:00 | 2026-27 | backfill.py | 0 match(es) | ⚠️ no data | 2s | — |
| 2026-12-12 23:14 | 2026-27 | backfill.py | 4 match(es) | ✅ 4 saved | 20m 06s | — |
| 2026-12-12 20:25 | 2026-27 | backfill.py | 3 match(es) | ✅ 3 saved | 20m 54s | — |
| 2026-12-11 20:48 | 2026-27 | backfill.py | 0 match(es) | ⚠️ no data | 2s | — |
| 2026-12-08 20:33 | 2026-27 | backfill.py | 0 match(es) | ⚠️ no data | 3s | — |
| 2026-12-08 20:09 | 2026-27 | backfill.py | 30 match(es) | ✅ 30 saved | 1h 00m | — |
| 2026-12-08 07:02 | 2026-27 | backfill.py | 0 match(es) | ⚠️ no data | 1s | — |
| 2026-12-04 01:48 | 2026-27 | backfill.py | 0 match(es) | ⚠️ no data | 3s | — |
| 2026-11-24 13:50 | 2026-27 | backfill.py | 10 match(es) | ✅ 10 saved | 31m 30s | — |
| 2026-11-17 08:35 | 2026-27 | backfill.py | 36 match(es) | ✅ 36 saved | 1h 16m | — |
| 2026-11-10 09:45 | 2026-27 | backfill.py | 37 match(es) | ✅ 37 saved | 2h 55m | — |
| 2026-11-10 07:02 | 2026-27 | backfill.py | 0 match(es) | ⚠️ no data | 1s | — |
| 2026-11-09 06:21 | 2026-27 | backfill.py | 10 match(es) | ✅ 10 saved | 52m 43s | — |
| 2026-10-27 07:59 | 2026-27 | backfill.py | 10 match(es) | ✅ 10 saved | 59m 12s | — |
| 2026-10-20 07:50 | 2026-27 | backfill.py | 10 match(es) | ✅ 10 saved | 49m 50s | — |
| 2026-10-13 07:00 | 2026-27 | backfill.py | 0 match(es) | ⚠️ no data | 1s | — |
| 2026-10-13 02:39 | 2026-27 | backfill.py | 13 match(es) | ✅ 13 saved | 50m 03s | — |
| 2026-10-13 01:47 | 2026-27 | backfill.py | 14 match(es) | ✅ 14 saved | 26m 21s | — |
| 2026-09-20 08:10 | 2026-27 | scrape_whoscored.py | fixtures sweep | ⚠️ 7 saved, 39 already had data, 4 failed | 10m 43s | — |
| 2026-07-07 | 2022-23 | bulk backfill (historic) | full season · 380 matches | ✅ 380 saved | — | — |
| 2026-07-07 | 2023-24 | bulk backfill (historic) | full season · 380 matches | ✅ 380 saved | — | — |
| 2026-07-04 | 2024-25 | bulk backfill (historic) | full season · 380 matches | ✅ 380 saved | — | — |
| 2026-07-01 | 2025-26 | bulk backfill (historic) | full season · 380 matches | ✅ 380 saved (149 played to date) | — | the default season |
