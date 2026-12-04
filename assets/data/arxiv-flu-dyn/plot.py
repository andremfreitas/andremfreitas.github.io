"""Weekly physics.flu-dyn submissions on arXiv (complete weeks only).

Usage: python plot.py papers.csv OUTDIR YYYY-MM-DD
"""
import sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

papers_csv, outdir, today = sys.argv[1], sys.argv[2], pd.Timestamp(sys.argv[3])

df = pd.read_csv(papers_csv, parse_dates=["week_start"], dtype={"id": str}).drop_duplicates("id")
df["primary_fd"] = df["primary"] == "physics.flu-dyn"
weekly = df.groupby("week_start")["primary_fd"].agg(primary="sum", total="count")
weekly = weekly[(weekly.index >= "2024-01-01") & (weekly.index + pd.Timedelta(days=7) <= today)]  # Jan 2024 on, complete weeks only
weekly["cross"] = weekly.total - weekly.primary
weekly.to_csv(f"{outdir}/arxiv_flu_dyn_weekly.csv")

plt.rcParams.update({"font.family": "Roboto", "font.size": 10})
fig, ax = plt.subplots(figsize=(9, 3.6), dpi=200)

x = weekly.index + pd.Timedelta(days=3.5)
ax.bar(x, weekly.primary, width=5.5, color="#0f6b61", label="primary category")
ax.bar(x, weekly.cross, width=5.5, bottom=weekly.primary, color="#9fd5ca", label="cross-listed")
ax.plot(x, weekly.total.rolling(8, center=True, min_periods=4).mean(),
        color="black", lw=1.5, label="8-week mean")

ax.set_ylabel("papers per week")
ax.set_xlim(x[0] - pd.Timedelta(days=7), x[-1] + pd.Timedelta(days=7))
ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7]))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", color="0.9", lw=0.7)
ax.set_axisbelow(True)
ax.legend(frameon=False, ncol=3, loc="lower left", bbox_to_anchor=(0, 1), borderaxespad=0.2)

fig.tight_layout()
fig.savefig(f"{outdir}/arxiv-flu-dyn-weekly.png", facecolor="white")
print(weekly.index[-1].date(), len(weekly), "weeks,", weekly.total.sum(), "papers")
