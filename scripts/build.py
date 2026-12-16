"""Build the DuckDB database from the raw parquet files and export summary tables."""
import pathlib
import os
import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
TABLES = ROOT / "outputs" / "tables"


def main():
    TABLES.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(ROOT / "data" / "nba_shots.duckdb"))
    # run SQL from the repo root so the relative parquet glob resolves
    import os
    os.chdir(ROOT)
    for f in sorted((ROOT / "sql").glob("*.sql")):
        print(f"running {f.name}")
        con.execute(f.read_text())
    order = {"zone_season": "season, zone", "zone_era": "era, zone",
             "team_season": "season, team", "player_mid_2026": "mid_fga desc"}
    for t, by in order.items():
        con.execute(f"copy (select * from {t} order by {by}) to '{TABLES / (t + '.csv')}' (header)")
        print(f"wrote outputs/tables/{t}.csv")
    print(con.sql("select season, count(*) fga, count(distinct game_id) games from shots group by 1 order by 1"))


if __name__ == "__main__":
    main()
