"""Shareable headline graphic (1080x1350): where NBA shots disappeared and appeared.

Each hexagon is a spot on the floor, colored by how much its share of all
field-goal attempts changed from 2003-04..2005-06 to 2025-26. Shots inside
10 ft are shown as one neutral zone because ESPN changed how it logs layup
locations over this period (see README limitations).
"""
import pathlib
import duckdb
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Arc, Circle, Rectangle, Wedge

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "charts"

# Light, muted palette shared by all my portfolio headline graphics.
BG, INK, INK2, LINE = "#fafaf7", "#1a1a1a", "#5f5f5a", "#8a8a84"
FELL, ROSE = "#c0623a", "#4a7bb0"          # muted rust / slate blue
NEUTRAL = "#e4e3dd"
CMAP = LinearSegmentedColormap.from_list("chg", [FELL, NEUTRAL, ROSE])


def court(ax):
    kw = dict(color=LINE, lw=1.4, fill=False, zorder=3)
    ax.add_patch(Circle((0, 0), 0.75, **kw))
    ax.plot([-3, 3], [-1.25, -1.25], color=LINE, lw=1.4, zorder=3)
    ax.add_patch(Rectangle((-8, -5.25), 16, 19, **kw))
    ax.add_patch(Arc((0, 13.75), 12, 12, theta1=0, theta2=180, color=LINE, lw=1.4, zorder=3))
    ax.plot([-22, -22], [-5.25, 8.95], color=LINE, lw=1.4, zorder=3)
    ax.plot([22, 22], [-5.25, 8.95], color=LINE, lw=1.4, zorder=3)
    ax.add_patch(Arc((0, 0), 47.5, 47.5, theta1=22.1, theta2=157.9, color=LINE, lw=1.4, zorder=3))
    ax.plot([-25, 25], [-5.25, -5.25], color=LINE, lw=1.4, zorder=3)


def main():
    con = duckdb.connect(str(ROOT / "data" / "nba_shots.duckdb"), read_only=True)
    df = con.sql("""select -y as lx, 41.75 - abs(x) as ly, dist_ft,
                           case when season = 2026 then 'now' else 'then' end as era
                    from shots
                    where not is_heave and (season between 2004 and 2006 or season = 2026)""").df()
    outer = df[df.dist_ft >= 10]
    n_then, n_now = (df.era == "then").sum(), (df.era == "now").sum()
    # +share for now, -share for then; summing per hex gives the change in share (points)
    w = np.where(outer.era == "now", 100.0 / n_now, -100.0 / n_then)

    fig = plt.figure(figsize=(10.8, 13.5), dpi=100, facecolor=BG)
    ax = fig.add_axes([0.04, 0.16, 0.92, 0.56], facecolor=BG)
    hb = ax.hexbin(outer.lx, outer.ly, C=w, reduce_C_function=np.sum, gridsize=30,
              extent=(-25, 25, -5.25, 32), cmap=CMAP, vmin=-0.25, vmax=0.25,
              mincnt=1, linewidths=1.2, edgecolors=BG, zorder=1)
    # inside 10 ft drawn as one flat zone
    clip = Rectangle((-25, -5.25), 50, 37.25, transform=ax.transData)
    hb.set_clip_path(clip)
    disc = ax.add_patch(Wedge((0, 0), 10, 0, 360, color="#efeee8", zorder=2))
    disc.set_clip_path(clip)
    ax.text(0, 3.2, "Inside 10 ft\n44% → 43%", ha="center", va="center", color=INK,
            fontsize=15, fontweight="bold", zorder=4)
    court(ax)
    ax.set_xlim(-25.5, 25.5); ax.set_ylim(-5.8, 32); ax.set_aspect("equal"); ax.axis("off")

    # headline
    fig.text(0.06, 0.945, "The NBA stopped shooting", color=INK, fontsize=40, fontweight="bold", va="top")
    fig.text(0.06, 0.888, "from the middle", color=INK, fontsize=40, fontweight="bold", va="top")
    fig.text(0.06, 0.835, "Change in where shots come from, 2003-06 vs 2025-26 regular seasons",
             color=INK2, fontsize=15, va="top")

    # big numbers
    for x, label, val, col in [(0.06, "Midrange shots", "37% → 15%", FELL),
                               (0.53, "Three-pointers", "20% → 42%", ROSE)]:
        fig.text(x, 0.79, label, color=INK2, fontsize=16, va="top")
        fig.text(x, 0.765, val, color=INK, fontsize=38, fontweight="bold", va="top")

    # legend bar
    lax = fig.add_axes([0.25, 0.135, 0.5, 0.014])
    lax.imshow(np.linspace(0, 1, 256)[None, :], aspect="auto", cmap=CMAP)
    lax.set_axis_off()
    fig.text(0.24, 0.142, "Fewer shots", color=INK2, fontsize=14, ha="right", va="center", fontweight="bold")
    fig.text(0.76, 0.142, "More shots", color=INK2, fontsize=14, ha="left", va="center", fontweight="bold")

    fig.text(0.06, 0.085, "A midrange jumper is worth 0.86 points. A three is worth 1.07.",
             color=INK, fontsize=17, va="top")
    fig.text(0.06, 0.035, "4.6M shots, ESPN play-by-play via sportsdataverse  ·  github.com/percy-thomas/nba-midrange",
             color=INK2, fontsize=12.5, va="top")
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "00_headline.png", facecolor=BG, dpi=100)
    print("wrote outputs/charts/00_headline.png")


if __name__ == "__main__":
    main()
