"""Download ESPN NBA play-by-play (sportsdataverse release) for the seasons we analyze.

Season label = the year the season ends (2026 = the 2025-26 season).
Files land in data/raw/ and are git-ignored (about 25 MB per season).
"""
import argparse
import pathlib
import urllib.request

BASE = ("https://github.com/sportsdataverse/sportsdataverse-data/releases/"
        "download/espn_nba_pbp/play_by_play_{season}.parquet")
RAW = pathlib.Path(__file__).resolve().parents[1] / "data" / "raw"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--first", type=int, default=2004)   # 2003-04: first near-complete season
    p.add_argument("--last", type=int, default=2027)    # 2026-27: season in progress
    p.add_argument("--force", action="store_true", help="re-download files that exist")
    args = p.parse_args()

    RAW.mkdir(parents=True, exist_ok=True)
    for season in range(args.first, args.last + 1):
        out = RAW / f"pbp_{season}.parquet"
        # the newest season is still being played, so always fetch it fresh
        if out.exists() and not args.force and season != args.last:
            print(f"{season}: already have it")
            continue
        print(f"{season}: downloading")
        urllib.request.urlretrieve(BASE.format(season=season), out)


if __name__ == "__main__":
    main()
