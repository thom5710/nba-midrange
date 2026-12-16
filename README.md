# The death of the NBA midrange

![Where NBA shots disappeared and appeared, 2003-06 vs 2025-26](outputs/charts/00_headline.png)

## 1. The question

In the early 2000s the long two-pointer was the most common shot in the NBA. How far has the league moved away from it, did the math justify the move, and who still takes midrange shots in 2025-26?

## 2. Data

| | |
|---|---|
| Source | ESPN NBA play-by-play, published by the [sportsdataverse](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/espn_nba_pbp) project |
| Seasons | 2003-04 through 2025-26, regular season only (23 seasons), plus 2026-27 to date (383 games through December 15, 2026) |
| Pulled | December 16, 2026 |
| Size | 24 parquet files, about 560 MB; 4.7 million field-goal attempts after filtering |

Every shot has court coordinates in feet. I checked them against the distance written in the play text ("misses 24-foot three point jumper") and they agree within about 0.3 ft on average, so I used the coordinates for every season. The 2003-04 file has 1,174 of 1,189 games; every later season is complete apart from the lockout (2011-12) and COVID (2019-20, 2020-21) seasons, which were short anyway.

## 3. Approach

1. `scripts/pull_pbp.py` downloads one parquet file per season.
2. `sql/01_shots.sql` builds one DuckDB table with a row per field-goal attempt. It drops free throws, playoff games and the All-Star game, computes distance from the basket, and assigns each shot to a zone:
   - **Rim** (0-3 ft) and **Short** (4-9 ft)
   - **Midrange**: any two-pointer from 10 ft out to the arc
   - **Corner 3** and **Above-break 3**
3. `sql/02_summaries.sql` rolls that up into shot mix and points per shot by zone and season, a then-vs-now comparison (2003-04 to 2005-06 pooled against 2025-26), and a midrange profile for every team-season.
4. `scripts/charts.py` draws the five analysis charts in `outputs/charts/`, and `scripts/headline.py` draws the summary graphic at the top of this page.

Two calls I had to make:

- **Which shots are threes.** ESPN only added an explicit "points attempted" field in 2025-26. For earlier seasons I use the play text ("three point"), a made shot worth 3, or the shot's position (beyond 23.75 ft, or 22 ft in the corners). Text and geometry agree on 99.4-99.7% of shots in the seasons I spot-checked (2003-04, 2009-10, 2014-15).
- **Points per shot** counts only the field goal itself. Free throws from shooting fouls aren't included, which understates shots at the rim the most.

## 4. Key findings

1. **The midrange lost more than half its share, and the three took all of it.** Midrange shots fell from 37% of attempts in 2003-04 to 2005-06 to 15% in 2025-26. Threes went from 20% to 42%. Shots within 10 ft of the rim barely moved (44% to 43%). The 2026-27 season so far looks the same: 15% midrange and 43% threes through December 15.
2. **The numbers backed the change, and still do.** A midrange shot was worth 0.79 points then and 0.86 now. A three is worth 1.07 in both periods. The midrange got more efficient as teams stopped forcing bad ones, but it's still the lowest-value shot on the floor.
3. **Today's most midrange-heavy team takes fewer than 2003-04's lightest.** Sacramento led the league at 23% of its attempts in 2025-26. In 2003-04 the team that took the fewest, Memphis, was at 30%. Across teams in 2025-26, how much a team leans on the midrange has almost no relationship with its overall points per shot (r = 0.05). What matters is who's taking them: Oklahoma City got 1.00 points per midrange attempt, close to the value of an average three, and Shai Gilgeous-Alexander alone scored 1.11 points per shot on 508 midrange attempts.

## 5. Charts

![Share of attempts by zone, 2003-04 to 2025-26](outputs/charts/01_zone_mix_by_season.png)

![Shot maps, then vs now](outputs/charts/03_shot_maps_then_now.png)

![Points per shot by zone, then vs now](outputs/charts/02_points_per_shot_then_now.png)

![Team midrange share, every team-season](outputs/charts/04_team_midrange_share.png)

![Teams in 2025-26: midrange share vs points per midrange shot](outputs/charts/05_teams_2025_26.png)

## 6. How to run it

```bash
pip install -r requirements.txt
python scripts/pull_pbp.py      # about 560 MB into data/raw/ (git-ignored); always re-fetches the current season
python scripts/build.py         # builds data/nba_shots.duckdb and outputs/tables/*.csv
python scripts/charts.py        # writes outputs/charts/*.png
python scripts/headline.py      # writes outputs/charts/00_headline.png
```

The summary tables in `outputs/tables/` are committed, so you can read the results without pulling the raw data.

## 7. Limitations and what I'd do next

- **The rim/short split is the shakiest line in the analysis.** In 2003-04 ESPN put 82% of layups exactly on the rim; by 2015-16 it was 8%, and today about a quarter of layups are logged at 4 ft or more. Some shots moved from "rim" to "short" only because of how they were coded. That's why I lean on the combined "within 10 ft" number, which is stable.
- **No defense.** ESPN play-by-play doesn't record how closely a shot was contested, so I can't tell whether today's midrange shots are better because shooters are better or because they only take open ones.
- **Points per shot ignores free throws**, so it undervalues shots that draw fouls, mostly at the rim.
- **Next:** add player-level shot charts for the midrange holdouts (Gilgeous-Alexander, Durant, DeRozan), and run the same comparison on playoff games, where the midrange is supposed to matter more because defenses tighten up.
