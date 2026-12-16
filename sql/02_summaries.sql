-- League shot mix and points per shot by zone and season (heaves excluded).
create or replace table zone_season as
select season, zone,
       count(*)                                         as fga,
       count(*) * 1.0 / sum(count(*)) over (partition by season) as share_of_fga,
       avg(made::int)                                   as fg_pct,
       avg(points)                                      as pts_per_shot
from shots
where not is_heave
group by season, zone;

-- Then vs. now: 2003-04 to 2005-06 pooled against 2025-26.
create or replace table zone_era as
select case when season between 2004 and 2006 then '2003-06' else '2025-26' end as era,
       zone,
       count(*)                                         as fga,
       count(*) * 1.0 / sum(count(*)) over (partition by era) as share_of_fga,
       avg(made::int)                                   as fg_pct,
       avg(points)                                      as pts_per_shot
from shots
where not is_heave and (season between 2004 and 2006 or season = 2026)
group by era, zone;

-- Team midrange profile per season.
create or replace table team_season as
select s.season, t.team, t.team_name,
       count(*)                                                      as fga,
       avg((s.zone = 'Midrange (10 ft to the arc)')::int)            as mid_share,
       avg(s.is_long_two::int)                                       as long2_share,
       avg(s.is_three::int)                                          as three_share,
       avg(case when s.zone = 'Midrange (10 ft to the arc)' then s.points end) as mid_pps,
       avg(s.points)                                                 as pts_per_shot
from shots s
join teams t using (season, team_id)
where not s.is_heave
group by s.season, t.team, t.team_name;

-- Players who still live in the midrange (2025-26, 300+ midrange attempts).
create or replace table player_mid_2026 as
select player_name,
       count(*) filter (where zone = 'Midrange (10 ft to the arc)')            as mid_fga,
       avg((zone = 'Midrange (10 ft to the arc)')::int)                        as mid_share,
       avg(case when zone = 'Midrange (10 ft to the arc)' then made::int end)  as mid_fg_pct,
       avg(case when zone = 'Midrange (10 ft to the arc)' then points end)     as mid_pps
from shots
where season = 2026 and not is_heave
group by player_name
having count(*) filter (where zone = 'Midrange (10 ft to the arc)') >= 300
order by mid_fga desc;
