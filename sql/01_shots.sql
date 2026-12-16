-- One row per regular-season field-goal attempt, 2003-04 through the current season.
-- Court coordinates are in feet; the baskets sit at x = +/-41.75, y = 0.
create or replace table shots as
with games as (
    -- ESPN files the All-Star game as regular season; keep only games between
    -- franchises that host at least 5 regular-season games that year (low enough
    -- for a season in progress, high enough to drop the one-off All-Star teams)
    select season, game_id, home_team_id, away_team_id
    from read_parquet('data/raw/pbp_*.parquet', union_by_name = true)
    where season_type = 2
    group by all
),
franchises as (
    select season, home_team_id as team_id
    from games group by all having count(*) >= 5
),
nba_games as (
    select g.season, g.game_id
    from games g
    join franchises h on h.season = g.season and h.team_id = g.home_team_id
    join franchises a on a.season = g.season and a.team_id = g.away_team_id
),
raw as (
    select p.*
    from read_parquet('data/raw/pbp_*.parquet', union_by_name = true) p
    semi join nba_games n on n.season = p.season and n.game_id = p.game_id
    where p.season_type = 2                        -- regular season only
      and p.shooting_play
      and p.type_text not ilike '%free throw%'
),
geo as (
    select
        season,
        game_id,
        cast(team_id as bigint)                      as team_id,
        shooter_player_id                            as player_id,
        shooter_player_name                          as player_name,
        type_text,
        text,
        scoring_play                                 as made,
        score_value,
        points_attempted,
        coordinate_x                                 as x,
        coordinate_y                                 as y,
        sqrt(power(abs(coordinate_x) - 41.75, 2) + power(coordinate_y, 2)) as dist_ft,
        -- corner three: within 14 ft of the baseline and 22 ft from the hoop
        (abs(coordinate_y) >= 22 and abs(coordinate_x) >= 33)               as in_corner,
        lower(text) like '%three point%'                                    as txt_three,
        lower(text) like '%two point%'                                      as txt_two
    from raw
),
flagged as (
    select *,
        -- points_attempted only exists from 2025-26 on. Before that, the play text
        -- usually says "three point", but not always, so fall back on made-3 value
        -- and on court geometry (unless the text explicitly says two).
        coalesce(points_attempted = 3,
                 txt_three or score_value = 3
                 or ((in_corner or dist_ft >= 23.75) and not txt_two)) as is_three
    from geo
)
select
    season,
    game_id,
    team_id,
    player_id,
    player_name,
    type_text,
    made,
    is_three,
    case when is_three then 3 else 2 end            as shot_value,
    case when made then (case when is_three then 3 else 2 end) else 0 end as points,
    x,
    y,
    dist_ft,
    case
        when is_three and in_corner      then 'Corner 3'
        when is_three                    then 'Above-break 3'
        when dist_ft < 4                 then 'Rim (0-3 ft)'
        when dist_ft < 10                then 'Short (4-9 ft)'
        else                                  'Midrange (10 ft to the arc)'
    end                                             as zone,
    (not is_three and dist_ft >= 16)                as is_long_two,
    dist_ft >= 40                                   as is_heave
from flagged;

-- team abbreviations: one row per team id and season, taken from the game headers
create or replace table teams as
select distinct season, cast(home_team_id as bigint) as team_id, home_team_abbrev as team,
       home_team_name || ' ' || home_team_mascot as team_name
from read_parquet('data/raw/pbp_*.parquet', union_by_name = true)
where season_type = 2;
