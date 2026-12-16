"""Draw the README charts from the DuckDB database and summary tables."""
import pathlib
import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, Rectangle
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
TABLES = ROOT / "outputs" / "tables"
CHARTS = ROOT / "outputs" / "charts"

# palette: fixed categorical order, text in neutral inks
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
ZONES = [  # (zone, color, short label) in fixed slot order
    ("Above-break 3", "#257de0", "Above-break 3"),
    ("Midrange (10 ft to the arc)", "#f47230", "Midrange"),
    ("Rim (0-3 ft)", "#00b894", "Rim"),
    ("Short (4-9 ft)", "#f2a600", "Short (4-9 ft)"),
    ("Corner 3", "#ee7fac", "Corner 3"),
]
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "text.color": INK,
    "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2,
    "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "figure.dpi": 100, "savefig.dpi": 200, "savefig.bbox": "tight",
})


LAST_FULL = 2026   # 2025-26, the latest finished season
NUDGE = {"Short (4-9 ft)": 6, "Midrange": -6}   # keep end labels apart when lines converge


def season_label(s):
    return f"{s-1}-{str(s)[2:]}"


def zone_mix():
    z = pd.read_csv(TABLES / "zone_season.csv")
    fig, ax = plt.subplots(figsize=(10, 5.6))
    for zone, color, label in ZONES:
        d = z[z.zone == zone].sort_values("season")
        full = d[d.season <= LAST_FULL]
        ax.plot(full.season, full.share_of_fga * 100, color=color, lw=2)
        # the season in progress: dotted link and an open marker
        cur = d[d.season >= LAST_FULL]
        if len(cur) > 1:
            ax.plot(cur.season, cur.share_of_fga * 100, color=color, lw=1.5, ls=":")
            ax.scatter(cur.season.iloc[-1:], cur.share_of_fga.iloc[-1:] * 100, s=28,
                       facecolor="white", edgecolor=color, lw=1.5, zorder=3)
        end = d.iloc[-1]
        ax.annotate(f"{label}  {end.share_of_fga:.0%}", (end.season, end.share_of_fga * 100),
                    xytext=(8, NUDGE.get(label, 0)), textcoords="offset points", va="center",
                    color=INK, fontsize=10)
    ax.set_xlim(2003.2, 2029.5)
    ax.set_ylim(0, 40)
    ticks = [2006, 2010, 2014, 2018, 2022, 2026]
    ax.set_xticks(ticks, [season_label(t) for t in ticks])
    ax.set_ylabel("Share of field-goal attempts (%)")
    ax.spines["bottom"].set_visible(False)
    ax.set_title("The midrange went from the most common NBA shot to one of the rarest",
                 loc="left", fontsize=14, fontweight="bold", pad=24)
    ax.text(0, 1.02, "Share of regular-season field-goal attempts by zone. Open circle = 2026-27 so far. "
            "Source: ESPN play-by-play via sportsdataverse.",
            transform=ax.transAxes, color=INK2, fontsize=10)
    fig.savefig(CHARTS / "01_zone_mix_by_season.png")
    plt.close(fig)


def pps_then_now():
    e = pd.read_csv(TABLES / "zone_era.csv").pivot(index="zone", columns="era", values="pts_per_shot")
    order = ["Rim (0-3 ft)", "Corner 3", "Above-break 3", "Short (4-9 ft)", "Midrange (10 ft to the arc)"]
    e = e.loc[order[::-1]]
    labels = {z: l for z, _, l in ZONES}
    fig, ax = plt.subplots(figsize=(9, 4.6))
    y = range(len(e))
    for i, (zone, row) in enumerate(e.iterrows()):
        ax.plot([row["2003-06"], row["2025-26"]], [i, i], color=GRID, lw=3, zorder=1)
    ax.scatter(e["2003-06"], y, s=90, color="#9c9c9c", zorder=2, edgecolor="white", lw=2, label="2003-04 to 2005-06")
    ax.scatter(e["2025-26"], y, s=90, color="#257de0", zorder=3, edgecolor="white", lw=2, label="2025-26")
    for i, (zone, row) in enumerate(e.iterrows()):
        ax.annotate(f"{row['2025-26']:.2f}", (row["2025-26"], i), xytext=(10, 0),
                    textcoords="offset points", va="center", fontsize=10)
    ax.set_yticks(list(y), [labels[z] for z in e.index])
    ax.set_xlim(0.7, 1.45)
    ax.set_xlabel("Points per field-goal attempt")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right", frameon=False)
    ax.set_title("Midrange jumpers got better, and they are still the worst shot on the floor",
                 loc="left", fontsize=13, fontweight="bold", pad=24)
    ax.text(0, 1.03, "Points per shot by zone (free throws and fouled shots not counted).",
            transform=ax.transAxes, color=INK2, fontsize=10)
    fig.savefig(CHARTS / "02_points_per_shot_then_now.png")
    plt.close(fig)


def draw_half_court(ax):
    c = INK2
    ax.add_patch(Circle((0, 0), 0.75, fill=False, color=c, lw=1))
    ax.add_patch(Rectangle((-8, -5.25), 16, 19, fill=False, color=c, lw=1))
    ax.add_patch(Arc((0, 13.75), 12, 12, theta1=0, theta2=180, color=c, lw=1))
    ax.add_patch(Arc((0, 0), 8, 8, theta1=0, theta2=180, color=c, lw=1))
    ax.plot([-22, -22], [-5.25, 8.95], color=c, lw=1)
    ax.plot([22, 22], [-5.25, 8.95], color=c, lw=1)
    ax.add_patch(Arc((0, 0), 47.5, 47.5, theta1=22.1, theta2=157.9, color=c, lw=1))
    ax.plot([-25, 25, 25, -25, -25], [-5.25, -5.25, 41.75, 41.75, -5.25], color=c, lw=1)


def shot_maps():
    con = duckdb.connect(str(ROOT / "data" / "nba_shots.duckdb"), read_only=True)
    q = """select y as lateral, 41.75 - abs(x) as depth, season
           from shots where not is_heave and (season between 2004 and 2006 or season = 2026)"""
    df = con.sql(q).df()
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.6))
    eras = [("2003-04 to 2005-06", df[df.season <= 2006]), ("2025-26", df[df.season == 2026])]
    for ax, (title, d) in zip(axes, eras):
        # share of the era's attempts per hex, so the two maps are comparable
        w = pd.Series(100.0 / len(d), index=d.index)
        hb = ax.hexbin(-d.lateral, d.depth, C=w, reduce_C_function=sum, gridsize=36,
                       extent=(-25, 25, -5.25, 30), cmap="Blues", vmin=0, vmax=0.6, mincnt=1,
                       linewidths=0.2, edgecolors="white")
        draw_half_court(ax)
        ax.set_xlim(-25.5, 25.5); ax.set_ylim(-6, 30)
        ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(title, fontsize=13, fontweight="bold", color=INK)
    cb = fig.colorbar(hb, ax=axes, orientation="horizontal", fraction=0.04, pad=0.03, extend="max")
    cb.set_label("Share of the season's field-goal attempts from that spot (%)  -  rim spot runs off the scale", color=INK2)
    cb.outline.set_visible(False)
    fig.suptitle("Where NBA shots come from: the band between the paint and the arc emptied out",
                 x=0.13, ha="left", fontsize=14, fontweight="bold", y=0.86)
    fig.savefig(CHARTS / "03_shot_maps_then_now.png")
    plt.close(fig)


def team_strip():
    t = pd.read_csv(TABLES / "team_season.csv")
    t = t[t.season <= LAST_FULL]   # finished seasons only; a partial season is too noisy per team
    fig, ax = plt.subplots(figsize=(10, 5.6))
    ax.scatter(t.season, t.mid_share * 100, s=22, color="#f47230", alpha=0.55, edgecolor="white", lw=0.6)
    low04 = t[t.season == 2004].nsmallest(1, "mid_share").iloc[0]
    hi26 = t[t.season == 2026].nlargest(1, "mid_share").iloc[0]
    ax.axhline(low04.mid_share * 100, color=INK2, lw=1, ls="--")
    for r, txt, off in [(low04, f"Fewest in 2003-04: {low04.team_name}, {low04.mid_share:.0%}", (10, 12)),
                        (hi26, f"Most in 2025-26: {hi26.team_name}, {hi26.mid_share:.0%}", (-10, 22))]:
        ax.scatter([r.season], [r.mid_share * 100], s=60, color="#f47230", edgecolor=INK, lw=1.2, zorder=3)
        ax.annotate(txt, (r.season, r.mid_share * 100), xytext=off, textcoords="offset points",
                    ha="left" if off[0] > 0 else "right", fontsize=10,
                    bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.9))
    ticks = [2006, 2010, 2014, 2018, 2022, 2026]
    ax.set_xticks(ticks, [season_label(s) for s in ticks])
    ax.set_ylim(0, 55)
    ax.set_ylabel("Midrange share of team's attempts (%)")
    ax.set_title("Today's most midrange-heavy team shoots fewer of them than 2003-04's lightest",
                 loc="left", fontsize=13, fontweight="bold", pad=24)
    ax.text(0, 1.03, "Each dot is one team-season. Midrange = two-pointers from 10 ft out to the arc.",
            transform=ax.transAxes, color=INK2, fontsize=10)
    fig.savefig(CHARTS / "04_team_midrange_share.png")
    plt.close(fig)


def team_2026():
    t = pd.read_csv(TABLES / "team_season.csv")
    t = t[t.season == 2026]
    league = pd.read_csv(TABLES / "zone_era.csv")
    lg3 = league[(league.era == "2025-26") & (league.zone == "Above-break 3")].pts_per_shot.iloc[0]
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.scatter(t.mid_share * 100, t.mid_pps, s=70, color="#257de0", edgecolor="white", lw=1.5)
    ax.axhline(lg3, color=INK2, lw=1, ls="--")
    ax.annotate(f"League above-break 3: {lg3:.2f} points per shot", (6.5, lg3), xytext=(0, 5),
                textcoords="offset points", color=INK2, fontsize=10)
    from adjustText import adjust_text
    labels = [ax.text(r.mid_share * 100, r.mid_pps, r.team, fontsize=9, color=INK)
              for _, r in t.iterrows()]
    adjust_text(labels, x=list(t.mid_share * 100), y=list(t.mid_pps), ax=ax,
                expand=(1.3, 1.6), arrowprops=dict(arrowstyle="-", color=GRID, lw=0.8))
    ax.set_xlabel("Midrange share of team's field-goal attempts, 2025-26 (%)")
    ax.set_ylabel("Points per midrange attempt")
    ax.set_title("The teams still shooting midrange in 2025-26, and whether it pays",
                 loc="left", fontsize=13, fontweight="bold", pad=24)
    ax.text(0, 1.03, "Only one team's midrange shots came close to the value of an average three.",
            transform=ax.transAxes, color=INK2, fontsize=10)
    fig.savefig(CHARTS / "05_teams_2025_26.png")
    plt.close(fig)


if __name__ == "__main__":
    CHARTS.mkdir(parents=True, exist_ok=True)
    zone_mix(); pps_then_now(); shot_maps(); team_strip(); team_2026()
    print("charts written to outputs/charts/")
