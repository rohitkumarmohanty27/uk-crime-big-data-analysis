"""Recheck the headline figures from the aggregated data. Run: python scripts/recheck.py"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from statsmodels.tsa.statespace.sarimax import SARIMAX

ROOT = Path(__file__).resolve().parents[1]
BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e7e7e7"
plt.rcParams.update({"font.size": 11, "axes.edgecolor": GRID, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False})

df = pd.read_csv(ROOT / "data/monthly_counts.csv", parse_dates=["month"]).set_index("month").asfreq("MS")

# 1. Out-of-sample forecast: train on data up to February 2020, before the first lockdown
fit = SARIMAX(df.violent[:"2020-02"], order=(1, 1, 1), seasonal_order=(1, 1, 1, 12)).fit(disp=0)
fc = fit.get_forecast(10)
mean, ci = fc.predicted_mean, fc.conf_int()
apr = pd.Timestamp("2020-04-01")
actual = df.violent[apr]
print(f"April 2020: actual {actual:,.0f}, forecast {mean[apr]:,.0f} "
      f"(95% interval {ci.loc[apr].iloc[0]:,.0f} to {ci.loc[apr].iloc[1]:,.0f}), "
      f"{100 * (actual / mean[apr] - 1):.0f}%")

# 2. Weapons vs drugs, only for months in which the weapons category exists
valid = df.loc["2013-05":, ["weapons", "drugs"]]
zeros = df.loc["2011-09":, ["weapons", "drugs"]].fillna(0)
print(f"Weapons/drugs correlation: {zeros.corr().iloc[0, 1]:.2f} with missing months as zero, "
      f"{valid.corr().iloc[0, 1]:.2f} on valid months")

# 3. Pooled weapons-possession rate
rate = pd.read_csv(ROOT / "data/weapons_rate_summary.csv").set_index("area")
rate["per_1000"] = 1000 * rate.weapons_incidents / rate.population_2011
print(rate.per_1000.round(2).to_string())

fig, ax = plt.subplots(figsize=(10, 5))
recent = df.violent["2017-01":"2020-12"]
ax.fill_between(mean.index, ci.iloc[:, 0], ci.iloc[:, 1], color=ORANGE, alpha=.18, lw=0, label="95% interval")
ax.plot(recent.index, recent, color=BLUE, lw=2, label="Recorded")
ax.plot(mean.index, mean, color=ORANGE, lw=2, label="SARIMA forecast (trained to Feb 2020)")
ax.plot([apr], [actual], "o", color=BLUE, ms=8, mec="white", mew=2)
ax.annotate(f"April 2020: {actual / 1000:.1f}K recorded\nvs {mean[apr] / 1000:.1f}K forecast", (apr, actual),
            xytext=(-150, -8), textcoords="offset points", color=INK)
ax.set_ylim(90_000, 210_000)
ax.yaxis.set_major_formatter(lambda v, _: f"{v / 1000:.0f}K")
ax.set_title("Recorded violent crime fell well below forecast in the first lockdown", loc="left", color=INK)
ax.set_ylabel("Offences per month", color=MUTED)
ax.grid(axis="y", color=GRID, lw=.8); ax.set_axisbelow(True)
ax.legend(frameon=False, loc="upper left", labelcolor=MUTED)
fig.tight_layout(); fig.savefig(ROOT / "images/lockdown_forecast.png", dpi=150); plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 4.5))
ax.plot(df.index, df.violent, color=BLUE, lw=2)
ax.set_ylim(0); ax.yaxis.set_major_formatter(lambda v, _: f"{v / 1000:.0f}K")
ax.set_title("Recorded violent and sexual offences per month, Dec 2010 to May 2021", loc="left", color=INK)
ax.grid(axis="y", color=GRID, lw=.8); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(ROOT / "images/violent_crime_trend.png", dpi=150)
