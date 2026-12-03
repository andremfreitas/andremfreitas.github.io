"""Weekly physics.flu-dyn submissions: stacked bars (primary vs cross-list) + trend."""
import sys, datetime as dt
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.patheffects as pe
from matplotlib import font_manager

papers_csv, outdir = sys.argv[1], sys.argv[2]
TODAY = pd.Timestamp(sys.argv[3]) if len(sys.argv) > 3 else pd.Timestamp(dt.date.today())

df = pd.read_csv(papers_csv, parse_dates=["week_start"], dtype={"id": str}).drop_duplicates("id")
df["is_primary"] = df["primary"] == "physics.flu-dyn"
weekly = (df.groupby("week_start")["is_primary"]
            .agg(primary="sum", total="count")
            .assign(cross=lambda d: d.total - d.primary))
weekly = weekly.reindex(pd.date_range(weekly.index.min(), weekly.index.max(), freq="7D"),
                        fill_value=0)
weekly.index.name = "week_start"
weekly["complete"] = weekly.index + pd.Timedelta(days=7) <= TODAY
weekly.to_csv(f"{outdir}/arxiv_flu_dyn_weekly.csv")

full = weekly[weekly.complete]
trend = full.total.rolling(8, center=True, min_periods=4).mean()

for f in ["Roboto", "Lato"]:
    if any(f == x.name for x in font_manager.fontManager.ttflist):
        plt.rcParams["font.family"] = f
        break

THEMES = {
    "light": dict(text="#191919", muted="#666666", grid="#e6e6e6",
                  primary="#0f6b61", cross="#8ccfc2", trend="#191919", surface="#ffffff"),
    "dark":  dict(text="#efefef", muted="#9c9c9c", grid="#333333",
                  primary="#73c7b6", cross="#2c5c54", trend="#efefef", surface="#1c1c1d"),
}

for mode, c in THEMES.items():
    fig, ax = plt.subplots(figsize=(11, 4.8), dpi=200)
    fig.patch.set_facecolor(c["surface"])
    ax.set_facecolor(c["surface"])
    x = weekly.index + pd.Timedelta(days=3.5)  # centre each bar on its week
    w = 5.6
    alpha = weekly.complete.map({True: 1.0, False: 0.35}).values
    for i, (xi, row) in enumerate(zip(x, weekly.itertuples())):
        ax.bar(xi, row.primary, width=w, color=c["primary"], alpha=alpha[i],
               edgecolor=c["surface"], linewidth=0.6, zorder=2)
        ax.bar(xi, row.cross, bottom=row.primary, width=w, color=c["cross"],
               alpha=alpha[i], edgecolor=c["surface"], linewidth=0.6, zorder=2)
    ax.plot(trend.index + pd.Timedelta(days=3.5), trend, color=c["trend"], lw=1.8,
            zorder=3, solid_capstyle="round",
            path_effects=[pe.Stroke(linewidth=4.2, foreground=c["surface"]), pe.Normal()])

    # Axes styling: recessive grid, no box.
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(c["muted"])
    ax.grid(axis="y", color=c["grid"], lw=0.8, zorder=0)
    ax.tick_params(colors=c["muted"], labelsize=9.5, length=0, pad=6)
    ax.tick_params(axis="x", length=4, color=c["muted"])
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 4, 7, 10]))
    ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(
        ax.xaxis.get_major_locator(), formats=["%Y", "%b", "%d", "%H", "%M", "%S"],
        zero_formats=["", "%Y", "%b", "%d", "%H:%M", "%H:%M"]))
    ax.set_xlim(weekly.index.min() - pd.Timedelta(days=4),
                weekly.index.max() + pd.Timedelta(days=12))
    ymax = weekly.total.max()
    ax.set_ylim(0, ymax * 1.12)
    ax.set_ylabel("papers per week", color=c["muted"], fontsize=10)

    # Title + subtitle, left aligned to the figure.
    fig.text(0.055, 0.955, "Fluid dynamics on arXiv, week by week", fontsize=15,
             fontweight="bold", color=c["text"], ha="left", va="top")
    first, last = weekly.index.min(), weekly.index.max()
    fig.text(0.055, 0.885,
             f"New physics.flu-dyn submissions, {first:%-d %b %Y} – {TODAY:%-d %b %Y} · "
             "faded bar = week in progress",
             fontsize=10, color=c["muted"], ha="left", va="top")

    # Legend (direct labels sit in the legend row; identity never colour-alone).
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    handles = [Patch(color=c["primary"], label="primary category"),
               Patch(color=c["cross"], label="cross-listed"),
               Line2D([], [], color=c["trend"], lw=1.8, label="8-week average")]
    leg = ax.legend(handles=handles, loc="upper left", ncol=3, frameon=False, fontsize=9.5,
                    handlelength=1.4, borderaxespad=0.2, bbox_to_anchor=(0, 1.06))
    for t in leg.get_texts():
        t.set_color(c["text"])

    # Direct label at the end of the trend line + year-on-year change.
    last = trend.dropna().index[-1]
    ax.annotate(f"{trend.dropna().iloc[-1]:.0f}/wk", xy=(last + pd.Timedelta(days=3.5), trend.dropna().iloc[-1]),
                xytext=(-6, 10), textcoords="offset points", ha="right", va="bottom",
                fontsize=9.5, fontweight="bold", color=c["text"],
                path_effects=[pe.withStroke(linewidth=3, foreground=c["surface"])])

    # Headline numbers in the corner.
    recent = full.total.iloc[-13:].mean(); ago = full.total.iloc[-65:-52].mean()
    fig.text(0.985, 0.955, f"{recent / ago - 1:+.0%} vs a year ago", fontsize=12, fontweight="bold",
             color=c["text"], ha="right", va="top")
    fig.text(0.985, 0.885, f"last 13 weeks · {len(df):,} papers in total · "
             f"{full.primary.sum() / full.total.sum():.0%} primary",
             fontsize=10, color=c["muted"], ha="right", va="top")

    fig.text(0.985, 0.02, "Data: arXiv API (export.arxiv.org), by submission date",
             fontsize=8, color=c["muted"], ha="right", va="bottom")
    fig.subplots_adjust(left=0.07, right=0.985, top=0.76, bottom=0.12)
    suffix = "" if mode == "light" else "_dark"
    fig.savefig(f"{outdir}/arxiv_flu_dyn_weekly{suffix}.png", facecolor=c["surface"])
    fig.savefig(f"{outdir}/arxiv_flu_dyn_weekly{suffix}.svg", facecolor=c["surface"])
    plt.close(fig)

print(weekly.tail(3))
print(full.total.describe())
print("recent13", full.total.iloc[-13:].mean(), "yearago13", full.total.iloc[-65:-52].mean())
print(full.groupby(full.index.year).total.mean())
