# CLAUDE.md — XEPL project guide (read this first)

**English Premier League match analytics.** Two outputs from one scraped dataset: an interactive
**web dashboard** (`epl_dashboard/`, static site) and a per-match **PNG infographic**
(`epl/renderer.py`). Cloned from the La Liga (XLALIGA) system; `xg_core/` is the shared model.

- **Live site:** root `index.html` redirects to `epl_dashboard/`. (Enable GitHub Pages on `main`.)
- This repo is self-contained: `epl/` pipeline, `epl_dashboard/` site, `xg_core/` model,
  `team_logos/epl/` crests, `epl_png/` published PNGs.

## CURRENT STATE
- **Populated — four seasons complete, 2026-27 live and real.** `2022-23`, `2023-24`, `2024-25` and
  `2025-26` are fully scraped (**380/380** matches each, 1,520 total). `2026-27` is in progress with
  **46/380 matches played (through matchday 6, as of 2026-09-20)** — all real FotMob results with
  the full WhoScored xG/shot/player layer scraped in, no placeholders remain (the 3 hand-added
  preview records from the promoted-club pipeline test were superseded automatically the first time
  a real `--full` sweep ran on a machine with actual network access; this project's sandboxed dev
  sessions are firewalled from FotMob/WhoScored, but a real machine is not — reach for one whenever
  a season needs real data pulled in, rather than hand-verifying scores via web research). Schedule
  spines live in `epl/schedules/`, raw scrapes in `epl/matches/<season>/`, and the shipped
  `epl_dashboard/{data.js,players.js,shots.js}` + `matches_detail/*.js` carry the full rich layer
  for all five seasons. `epl/team_colors.py` and `team_logos/epl/` already have real kit colours
  and crests for the three promoted clubs (Coventry City, Hull City, Ipswich Town, replacing
  relegated Burnley/West Ham United/Wolverhampton Wanderers).
- **To add or refresh a season** — run on a machine with network + Chrome (the scrapers need
  FotMob/WhoScored, which are firewalled in some CI/cloud environments, this one included — see
  the FotMob endpoint gotcha below). Swap the `--season` value (e.g. `2026-27`):
  ```bash
  py epl/build_schedule.py --season 2026-27 --full     # FotMob 47 → standings/results spine (whole season)
  py epl/download_crests.py                             # crests → team_logos/epl/
  py epl/scrape_whoscored.py --season 2026-27           # ~1h, Chrome (rich xG/shot/player layer)
  py epl/render_missing.py --season 2026-27              # PNGs for matches scraped in bulk, publish to epl_png/
  py epl_dashboard/build_match_details.py && py epl_dashboard/build_players.py \
    && py epl_dashboard/build_database.py && py epl_dashboard/build_shots.py \
    && py epl_dashboard/build_player_lab.py && py epl_dashboard/build_data.py \
    && py epl_dashboard/build_team_pages.py && py epl_dashboard/build_player_pages.py \
    && py epl_dashboard/build_split.py
  git add -A && git commit -m "EPL 2026/27 data" && git push
  ```
  Or just `py epl_dashboard/build_site.py`, which runs the same ten builders (render_missing
  first, build_split last) in one call. **`build_split.py` must be the LAST step of every
  rebuild** — see the per-season bundles gotcha below; skipping it (or running it out of order)
  leaves the live site on the previous build even though `data.js`/`players.js`/`shots.js` look
  freshly generated on disk. For a routine refresh once a season is underway,
  `py epl/build_schedule.py --season 2026-27` (no `--full`) sweeps only what's new — a handful of
  requests instead of 300+ — or run `py epl/weekly_update.py` for schedule refresh + scrape +
  push in one command (see the automation gotcha below).

## Config
FotMob league **47** (`EPL_FOTMOB_LEAGUE_ID`); WhoScored
`Regions/252/Tournaments/2/England-Premier-League` (`EPL_WHOSCORED_URLS`); Understat slug `EPL`;
crests `team_logos/epl/`; PNGs `epl_png/` (`EPL_PNG_SUBDIR`); raw scrapes `epl/matches/`
(`EPL_MATCH_DIR` for rebuilds in a clean clone).

## European zones (season-aware)
UCL cut is **top 5** for 2024/25 & 2025/26 (England's coefficient-earned 5th place), **top 4** for
earlier seasons; then Europa, Conference play-off, bottom 3 relegation. Lives in
`epl_dashboard/app.js` `zoneOf()`/`uclSpots()` AND the projection Monte-Carlo — edit both if you
change it.

## Projection model
`app.js` `computeStrengths()`/`priorSeasonStrengths()`/`runProjection()`: Poisson attack/defence
strengths on a 50/50 goals+xG blend (`XG_W`), shrunk (w=6 games/venue) toward LAST season's
strengths regressed 40% (`REG`); promoted clubs inherit the relegated trio's average. Last season's
bundle is fetched in the background and the projection re-renders when it lands. Picked by
backtest (predict 2024-25/2025-26 finals from MD1-6: ~10.4 pts RMSE vs ~11.6 for the old
goals-only/flat-prior model) — re-run a backtest before retuning, don't tune to a desired order.

## Design system — "Broadcast Kinetic"
The dashboard skin (`epl_dashboard/styles.css`, `match.css`) is a live-sport broadcast-graphics
identity: carbon ground, ONE signal accent colour (`--accent: #a855f7`, "Premier League purple" —
picked instead of La Liga's lime so the two forks don't look identical), chamfered plates
(`clip-path: var(--plate-cut)`), slanted tabs/buttons/chips (`--slant`/`--slant-sm`), condensed
italic display type (Barlow Condensed/Barlow), and hatched diagonal-stripe comparison bars
(`--hatch-accent`) instead of flat fills. `--brand-red: #ff2a4d` is the only other semantic colour
(negative/relegation) and is shared with La Liga on purpose — it's sport-neutral. No
`border-radius` anywhere in this skin. Ported from `XLALIGA`'s `feat/dashboard-beta` branch —
re-derive the accent per fork rather than copying another sport's colour blindly.

## Gotchas
- **Header is two rows at every width, the same in XLALIGA and XEPL** — brand + season picker on row 1,
  `nav.tabs` takes the whole of row 2 (`order: 3; flex: 1 0 100%`). Don't bring back a one-row header
  breakpoint: nine tabs next to the wordmark got clipped behind the season picker on wide screens.
  Tab strips and the Match Centre section bar fade only on the side that hides more (`wireScrollFade` in
  `app.js`/`match.js`, `.scroll-fade` in `styles.css`).
- **"Season story" above the table is written client-side** (`app.js renderInsights`) from standings,
  `teamPoints()`/`AGG` and players — leader, best xG difference, over/under-achiever vs expected points,
  top scorer — each tile naming a different club where it can. Hebrew comes from `data-he-html` on
  each tile, so new sentences need both languages.
- **Player Lab URLs carry the player**: `#<season>/playerlab/<Team @@ Player>` is kept in the address bar
  and the "Copy link" button copies it; opening that link selects the player.
- **Team-matcher must NOT strip "united"/"city"** — `epl/scrape_whoscored._key` keeps them so the
  two Manchester clubs never collide (the analogue of La Liga's "don't strip real" rule).
- **xG/xA come from `xg_core/`** (shared, league-agnostic; EPL passed as the league key, falls
  back to the `_global` shift until an EPL corpus is trained).
- **Raw match JSONs are gitignored** (`epl/matches/20*/*.json`, ~2 MB each). The dashboard ships
  the derived `epl_dashboard/matches_detail/*.js` instead.
- **players.js fields are `g`/`a`/`xg`/`mp`** (not `goals`/`assists`); `app.js` reads those.
- **Scores come from WhoScored, not the FotMob schedule** — FotMob's historical/mid-season feed
  reports `0-0` for some games (17 in 2022-23, 9 in 2023-24, 1 in 2024-25) and null for unplayed
  fixtures. `build_data` prefers the rich WhoScored score whenever a match has scraped events (it
  matches the event-derived score for every match, every season); the schedule is only the fallback.
- **The site loads per-season bundles, not the monolithic files.** `index.html`/`match.html` load
  `epl_dashboard/data/index.js` (`window.LL_INDEX`: season list + a content-hash `v` cache-buster +
  `teamColors`) statically; `app.js`/`match.js` fetch `data/<season>.js` on demand
  (`loadSeason()`/`loadSeasonData()`) instead of the old monolithic `data.js`/`players.js`/
  `shots.js` (those three still get written by their builders and stay in git — `build_split.py`
  slices them into `data/`). **`build_split.py` must run LAST**, after `build_data.py` — it reads
  `data.js` off disk. Forgetting it (or running it before `build_data.py`) means the site silently
  keeps serving the previous build's `data/*.js` bundles.
- **Player Lab event files are keyed by SEASON, not just team** —
  `player_lab/<season>/<team-slug>.js` (`window.LL_PLAYERLAB[season][team]`), rebuilt from scratch
  every run by `build_player_lab.py` so a stale team-only file never lingers. `app.js`'s
  `plLoadTeam()`/`plEvents()` read `[season][team]`; a naive `[team]`-only key would sum a
  player's shot/pass maps across every scraped season instead of the one on screen.
- **Match Centre team-colour collision guard** — `match.js` `teamColours()` measures the CIE76 ΔE
  between the home/away primaries (from `epl/team_colors.py` via `LL_INDEX.teamColors`); two clubs
  whose primaries are near-identical (e.g. Liverpool vs Nottingham Forest, both red) fall back the
  away side to its secondary kit colour, then to a neutral. Every downstream mark (shot map, pass
  network, stat bars) reads `D.home.color`/`D.away.color` **after** this runs, so add new
  colour-coded marks after `boot()` sets them, not before.
- **In-browser PNG export** (`match_export.js`, `window.LL_EXPORT.render/download`) draws the match
  board straight to a `<canvas>` in the Broadcast Kinetic skin and downloads it client-side — no
  server, works on the deployed GitHub Pages site. It's the "Download image" button next to the
  pipeline-rendered "Pipeline PNG" link in the Match Centre header; the pipeline PNG is still
  needed for anything that posts a pre-rendered image (e.g. social automation), so both stay.
- **`epl/render_missing.py`** renders PNGs from raw match JSONs for matches scraped in bulk
  (`scrape_whoscored.py` only saves JSON, no image) and publishes them to `epl_png/` — a PNG that
  only exists in the git-ignored `epl/output/` 404s on GitHub Pages. It's the first step of every
  rebuild (`build_site.py`, `renderer._refresh_web_dashboard_db`); `build_data.py`'s `_find_png()`
  also self-heals by copying an `epl/output/`-only PNG into `epl_png/` the next time it runs.
- **FotMob's fixture feed moved twice** — `api.fotmob.com/matches?date=` (the original token-free
  XML feed) went LIVE-ONLY in 2026: root `<live>/<exmatches>`, `?date` is ignored, so it rarely has
  anything for a past or future date any more. `build_schedule.py` and `scraper.fotmob_fetch_wc_matches`
  now try `www.fotmob.com/api/data/leagues?id=47&season=` (whole season, one request, carries the
  round number) and `www.fotmob.com/api/data/matches?date=` (site API, every league that day)
  first, falling back to the legacy XML endpoint only if those come back empty. Every one of these
  is blocked from this sandboxed session's network policy (403 via the proxy) — the openfootball
  static mirror (`raw.githubusercontent.com/openfootball/football.json`) is reachable here but its
  future-season files can be placeholder/template data, not confirmed fixtures — don't trust it for
  real team names. Run the scrapers on a machine with real network access.
- **"Premier League" is not a unique league name on FotMob** — at least a dozen countries (Russia,
  Egypt, Wales, Canada, Kazakhstan, Ukraine, Belarus, Azerbaijan, …) run a division literally named
  "Premier League". `_is_epl`/`_is_our_league` (`build_schedule.py`, `scraper.py`) always accept an
  exact FotMob league id match, but gate the *name* fallback on the England country code (`ccode`)
  — matching by name alone would occasionally pull in a foreign league's fixtures on a day-sweep.
- **Matchday isn't always in FotMob's feed.** `build_schedule.py`'s `_fill_missing_rounds` tries,
  in order: the round field the payload already carries; the fixture order; kickoff order; then
  earliest-fit packing (each fixture in date order drops into the earliest round with a free slot
  and neither team in it — robust to postponed/rearranged games, unlike a naive "new round when a
  team recurs" split, which fragments the season). If nothing validates, matchday is left empty
  rather than published wrong.
- **`build_schedule.py` is incremental by default** — with a schedule already on disk it sweeps
  from a few days before the last finished match to a fortnight ahead and merges in
  (`sweep_window`/`merge_matches`); `--full` forces the whole season window (needed once, when a
  season is brand new). `--debug-day YYYY-MM-DD` dumps what a date's feed actually contains and
  `--probe-endpoints YYYY-MM-DD` tries every known fixture source — reach for these before assuming
  "no matches" means the season hasn't started.
- **`EPL_SKIP_DASHBOARD_REFRESH=1`** skips `renderer._refresh_web_dashboard_db()` entirely —
  `backfill.py` sets it for the whole batch and rebuilds once at the end instead, because the
  per-match refresh re-reads every season and rewrites every derived file (fourteen full rebuilds
  racing a live Chrome, for a fourteen-match batch, is how you crash the machine). **`build_site.py`
  does NOT set this env var before its own `render_missing.main()` step** — if a season has a
  backlog of bulk-scraped matches that were never rendered (e.g. `scrape_whoscored.py` ran for
  weeks without anyone running the renderer), plain `py epl_dashboard/build_site.py` hits the exact
  same cascade on that whole backlog even though it's not `backfill.py`: 33 unrendered matches took
  over 2 hours and was still going. Clear any backlog first with
  `EPL_SKIP_DASHBOARD_REFRESH=1 py epl/render_missing.py --season <season>` (seconds per match
  instead of minutes), *then* run `build_site.py` (or the remaining seven builders directly) — don't
  reach for plain `build_site.py` as the first move on a season that hasn't been rendered in a while.
- **Box entries (Team Lab "Box entries · per game") are derived, not scraped** — `build_data._box_entries`
  reads `epl_dashboard/matches_detail/<id>.js` and counts completed open-play passes + successful
  take-ons that start outside the opponent's box (x≥83, 21.1≤y≤78.9) and end inside it; corners are
  excluded. Stored per match as `m.box = [home, away]`; `app.js renderBoxTable` averages made/allowed per
  team. WhoScored has no carry events, so dribble-free carries into the box aren't counted — the
  numbers run below Opta's "box entries". Needs `build_match_details.py` before `build_data.py`.
- **Game state (Team Lab "Game state")** — `build_data._goal_timeline` stores `m.gt = {len, g:[[min, 0 home|1 away]]}`
  from `matches_detail/<id>.js` goals (only when they add up to the final score); `app.js gameStateRows` turns it
  into % of time leading / level / trailing, scored-first %, points won from behind and points dropped from ahead.
  WhoScored minutes run through stoppage (45+2 = 47), so the clock is approximate around half-time.
- **Team page (`team.html` + `team.js` + `team.css`, data `team_pages/<season>.js` from `build_team_pages.py`)** — opened
  from the **Teams** tab cards and every team name in the Standings / Team Lab "When goals happen" tables;
  URL `team.html#<season>/<Team>`. Formation = starting WhoScored position codes grouped into lines
  (DR/DC/DL · DMC · MC/MR/ML/DMR/DML · AMx · FWx); probable XI = most used shape, each slot filled by whoever started
  there most. **Roles on the XI come from average position, not the WhoScored code** (`build_team_pages.add_roles`):
  each player's median touch per start (`matches_detail` `heat`) → `ap:[x,y]`; central midfielders (DMC/MC/AMC) are compared
  with the other central XI players on the same line — 2.5+ deeper drops a level, 2.5+ higher climbs one; a pair only
  splits one way (MC pair → holder marked DMC; DMC pair → runner marked MC). Wide players keep their code (winger
  touches sit high and would skew the mean). `team.js renderXI` draws width from `ap` and lifts high full-backs. Strengths/weaknesses = metrics ranked 1..20 (top/bottom 3), sentences in both languages in `team.js M`.
  Goal maps use the shooter's frame (x 100 = goal, y 100 = shooter's left); flank "allowed" is stored in the
  defending club's own frame. `build_team_pages.py` reads data.js → run after `build_data.py`, before `build_split.py`
  (whose `v` hash includes team_pages, and which versions team.html's assets).
- **Club comparison page (`compare.html` + `compare.js` + `compare.css`)** — linked from the Teams tab call-out
  (`#compareLink`, href set in `app.js renderTeams`) and the team page header (`#tpCompare`); URL `compare.html#<season>`.
  Eight graphics: rank grid (every metric's 1..20 rank, `C` catalogue in compare.js: dir hi / lo / n = style, no good or
  bad), one-metric strip, style map with presets (quadrant names are listed top-right, top-left, bottom-right,
  bottom-left; "better" is always right / up, lower-is-better axes are flipped), position race (UCL band follows `uclSpots`: top 5 in 2024-25/2025-26, else top 4; last column = latest
  matchday with ≥5 games played; games brought forward from later rounds count there), club v club, where they win the
  ball (smoothed 12x8 `winGrid`), pass networks (`net`: XI at average position, links ≥1.5 passes/game, from
  `matches_detail` `recv`), and rolling-5 xG form. Hebrew for JS-drawn labels keys off `data-site-lang` (brand.js),
  not `lang`/`dir`.
- **Comparison page, graphics 9–12** (same `compare.html`): game state (`gameState` {lead/level/trail: [mins, xgF/90, xgA/90]},
  from `m.gt` + shot minutes), where they lose the ball (`lossGrid`, sorted by `ownLoss`), pass sonar (`sonar` 16 bins
  [share %, avg m, completion %], bin 0 = forward, counter-clockwise = to the left) and goal dependence (scorer shares from
  LL_PLAYERS). `pressShot` (high win → own shot within 10 s) and `ownLoss` (losses in own third, lower is better) are
  in the press group of the rank grid.
- **Player comparison page (`player_compare.html` + `player_compare.js`, styles in `compare.css`)** — linked from the
  Players tab (`#playerCompareLink`) and the club comparison header; URL `player_compare.html#<season>/<Team @@ Player>`.
  Position group = the code the player started in most (`team_pages` `ppos`, fallback `p.pos`): GK / CB / FB / CM / AM+wingers / FW.
  FWL/FWR (WhoScored's wide forwards in a 4-3-3) count as wingers, only FW as a striker.
  Percentiles are per group among players past the minutes floor (auto = 30% of the most minutes, 90..900). Player map
  scatter, percentile pizza + 6 most similar (distance between percentile vectors), player v player, best 5 per position.
  Each player also has `pctAll` (percentile v every outfield player): Player v player switches to it automatically when the
  two are in different groups, and "Other positions" in the similar list uses it to find cross-position look-alikes.
  Clicking a profile wedge or its label opens that stat's top 10 (`renderBoard`: same position or all outfield players,
  the current player's own rank added below when outside the top 10; a row opens that player's profile).
  Sections 5 (Season by season) and 6 (Finishing v xG) need every season: when they scroll near the screen the page
  loads the other `data/<s>.js` + `team_pages/<s>.js` (`loadAllSeasons`), builds each season's pool (`poolFor`, cached)
  and finds the player by WhoScored `pid` (name fallback; mid-season moves are summed). Role score = mean percentile over
  `ROLE[group]`. Finishing uses `npg` v `npxg` with a 90% Poisson band (xG ± 1.645·√xG).
- **Player profile additions (player_compare.js, 2026-12):**
  - Keepers: `gk_prev` (goals prevented = xGOT faced − conceded, per 90) and `save_pct` are derived in `DER`, only for
    `grp === "GK"`; keepers get their own KPI row, ROLE.GK and a column in "Best by position".
  - KPI "rating" is labelled **WhoScored rating** (it is WhoScored's, not FotMob's). Under 900 minutes the profile shows a
    "Small sample" chip (`SMALL`).
  - Labels on the player map and finishing chart share `placer()` (box avoidance).
  - Sections 5–6 read **`data/players_all.js`** (`window.LL_PSEASONS = {fields, seasons:{s:{crests, rows}}}`, ~0.4 MB,
    `pos` already resolved from team_pages `ppos`), written by `build_split.py` (`_players_all`), instead of loading every
    season bundle. `poolFor` uses the full LL_PLAYERS when loaded, else these rows.
  - "Where they play / Passing partners / Form, match by match" read **`player_pages/<season>.js`**
    (`build_player_pages.py`: 12x8 touch grid `h`, top-6 `to`/`fr` completed-pass partners, `f` = every appearance
    [id, date, opp, home, started, mins, rating, g, a, xg, xa, gf, ga]), loaded when a profile opens. Run it after
    build_data.py, before build_split.py (its `v` hash includes these files). Heat colour is scaled to the 95th-percentile
    cell so corner-flag touches don't wash it out.
  - "Download image" (`exportProfile`): the pizza SVG with computed styles inlined, drawn on a canvas; its text is redrawn
    with `fillText` so the web fonts apply. Colours come from what is on screen (works in both designs).
  - Player names link to the profile everywhere: `app.js pLink/profUrl` (Players table, leaders, Standouts, spotlight,
    radar head, Player Lab "Full profile →") and `team.js profUrl` (XI dots, starters table).
- **Club comparison 13–14:** set pieces (`renderSetPieces`, from LL_SHOTS: Corner / Set Piece / Free Kick, penalties apart,
  xG for/against per game, share of non-penalty xG) and home v away (`renderHomeAway`, points per game dumbbell from
  `LL_DATA.matches`).
- **Style metrics come from the raw event files** (`style_metrics.py`, called per match by `build_team_pages.py`):
  block height (avg x of ball wins), high ball wins (x ≥ 62), counter-press (% of open-play losses won back within 5 s
  — counts only an explicit ball-winning action, so it runs low, ~9%), field tilt, possession (FotMob stat), long-ball %,
  short goal kicks, aerial %, fouls, plus the ball-win grid. Raw files are git-ignored: a clone without them gets `null`
  for these and the page leaves them out. Reading ~1,630 raw files makes `build_team_pages.py` take ~1.5 min.
- **Team names are canonicalised to the schedule spine** (`build_match_details.team_name`, used by build_match_details and
  build_players): the schedule's name for the match by FotMob id, else an accent-folded match to a schedule name, so
  one club never splits in two across the Team Lab / Player Lab / team pages. The fold only strips punctuation and
  accents, so "Manchester United" / "Manchester City" stay apart.
- **XEPL has no `server.py` / Scraper button** — the team/player page builders are wired into `build_site.py` and
  `renderer._refresh_web_dashboard_db` only (XLALIGA also lists them in `server.py REBUILD_STEPS`).
- **Ported pages use the purple accent** — every lime (`#d7ff3a`, `rgba(215,255,58,…)`, `--hatch-lime`) from
  XLALIGA became `#a855f7` / `rgba(168,85,247,…)` / `--hatch-accent`, and "green"/"ירוק" in the hints became
  "purple"/"סגול"; the AM / "create" category colour is pink `#ff9ad5` (XLALIGA's `#c58cff` is too close to the accent).
- **Distance covered (Team Lab "avg km per game") is FotMob's team stat, not the scrape** — it's
  tracking data, so no WhoScored/Opta event ever carries it. `epl/fetch_team_stats.py --season <s>`
  finds the "distance" entry among the team stats in FotMob's league payload (falls back to guessed
  `data.fotmob.com/stats/47/season/<id>/<name>.json` URLs) and writes the tracked
  `epl/team_stats/DISTANCE_<season>.json`; `build_data.build_distance` maps it onto schedule names by
  FotMob team id → `LL_DATA.seasons[s].distance`. `weekly_update.py` runs it before `backfill.py`.
  If FotMob renames the stat, `--dump` lists what the payload offers. FotMob only has it for recent
  seasons — older seasons show the empty state.
- **WhoScored names clubs shorter than the schedule does** ("leeds", "brighton", "tottenham", "hull", "bournemouth"). `scraper._ws_team_keys` returns the full key plus the short form for the live match search (never shortening the Manchester/Sheffield clubs); a full-name-only key is what left 9 of the first 60 2026-27 matches FotMob-only.
- **FotMob-only fallback shots**: FotMob shotmap x/y are pitch metres (105x68) from the shooter's attacking side, so `_parse_fotmob_shots` rescales and never flips. The shotmap has no big-chance tag, so those matches run ~30% under FotMob's xG until `backfill.py --redo-partial` (run weekly by `weekly_update.py`) gets the WhoScored stream.
- **A WhoScored failure used to be invisible and permanent** — the match still saved (FotMob shots
  only, no event stream), so a plain "already scraped" check counted it done and no later run
  would ever fill in the maps/lineups/pass network. `backfill.py` now classifies each match
  none/partial/full (`_scrape_state`) and `--redo-partial` retries only the partials.
- **`PROGRESS.md` is an append-only journal, not hand-maintained prose** — `epl/progress_log.py`
  (`log_scrape`/`log_platform`/`log_lesson`) is called automatically from `run_match.py`,
  `scrape_whoscored.py` and `backfill.py`, so every scrape — scheduled task, bulk backfill, or a
  manual run — leaves a row in the Scrape log table whether it succeeded or not. Write the Platform
  and Lessons sections by hand or with `py epl/progress_log.py platform "..."` /
  `... lesson --worked/--failed "..."`. `epl/check_data.py --season <season> [--detail]` reports
  what each scraped match's raw JSON actually contains (sources, event count, xG, player count) —
  reach for it before assuming a thin dashboard page means a scrape bug rather than a partial scrape.
- **Two ways to automate scraping on a Windows machine**: `epl/register_tasks.ps1` registers one
  Scheduled Task per fixture that runs `run_match.py --fotmob-id <id>` directly (needs `GIT_TOKEN`
  in `.env` for `git_ops.py`'s auto-push). `epl/register_fixture_tasks.ps1` is the newer,
  token-free alternative: one Scheduled Task per fixture that instead runs
  `epl/weekly_update.py --season <season>` at kick-off+3h, which re-sweeps the whole season
  (fixtures refresh + `backfill.py` for anything newly finished) and pushes with plain `git push`
  against the local clone's own already-authenticated remote — no token needed. Both can coexist;
  `weekly_update.py` is also runnable on its own fixed weekly schedule via
  `epl/register_weekly_task.ps1` as a safety net that catches whatever a missed per-fixture run did.
