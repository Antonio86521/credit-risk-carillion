import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from scipy.optimize import fsolve
from scipy.stats import norm

FILE = "credit_model.xlsx"
R, MU, T = 0.03, 0.06, 1      # same as the Inputs tab
ALARM = 0.05                  # warning level
COMPANIES = {"Carillion": "#1B6CA8", "Balfour Beatty": "#C8641B"}   # tab name: colour


def merton(E, sE, F):
    """Return asset value, asset volatility, distance to default and PD."""
    def gap(x):
        V, s = np.exp(x)
        d1 = (np.log(V / F) + (R + s**2 / 2) * T) / (s * np.sqrt(T))
        d2 = d1 - s * np.sqrt(T)
        equity = V * norm.cdf(d1) - F * np.exp(-R * T) * norm.cdf(d2)
        return [equity / E - 1, norm.cdf(d1) * s * V / (E * sE) - 1]

    x, _, ok, _ = fsolve(gap, np.log([E + F, sE * E / (E + F)]), full_output=True)
    if ok != 1:
        return [np.nan] * 4
    V, s = np.exp(x)
    dd = (np.log(V / F) + (MU - s**2 / 2) * T) / (s * np.sqrt(T))
    return [V, s, dd, norm.cdf(-dd)]


def run(tab):
    """Read one company's tab (headers in row 3) and run the model on every month."""
    df = pd.read_excel(FILE, sheet_name=tab, header=2, usecols="A:F", nrows=24)
    df.columns = ["date", "mcap", "vol", "short_debt", "long_debt", "default_point"]
    df["date"] = pd.to_datetime(df["date"]) + pd.offsets.MonthEnd(0)
    df["vol"] = pd.to_numeric(df["vol"], errors="coerce")
    df = df[df["vol"] > 0].reset_index(drop=True)
    df[["asset_value", "asset_vol", "dd", "pd"]] = [
        merton(e, s, f) for e, s, f in zip(df["mcap"], df["vol"], df["default_point"])
    ]
    df.insert(0, "company", tab)
    return df


results = pd.concat([run(tab) for tab in COMPANIES], ignore_index=True)
results.to_csv("comparison_results.csv", index=False)

for value, title in [("dd", "Distance to default"), ("pd", "Probability of default")]:
    table = results.pivot(index="date", columns="company", values=value)[list(COMPANIES)]
    print(f"\n{title}\n{table.to_string(float_format=lambda x: f'{x:.4f}')}")

for tab in COMPANIES:
    alarms = results[(results["company"] == tab) & (results["pd"] > ALARM)]
    first = alarms["date"].iloc[0].strftime("%B %Y") if len(alarms) else "never"
    print(f"\n{tab}: first month above {ALARM:.0%} = {first}", end="")
print()

# Chart: distance to default (lower = closer to default)
fig, ax = plt.subplots(figsize=(10, 5.5))
top = results["dd"].max() * 1.25
for tab, colour in COMPANIES.items():
    df = results[results["company"] == tab]
    ax.plot(df["date"], df["dd"], color=colour, lw=2.5, marker="o", ms=5, label=tab)
    last = df.iloc[-1]
    ax.annotate(f"PD {last['pd']:.0%}", (last["date"], last["dd"]), xytext=(0, 9),
                textcoords="offset points", ha="center", color="#222222", weight="bold")
alarm_dd = -norm.ppf(ALARM)   # the distance to default that gives a 5% PD
ax.axhline(alarm_dd, color="#999999", lw=1, ls="--")
ax.text(results["date"].min(), alarm_dd + 0.15, "Alarm level (5% PD)", color="#555555")
for day, label in [("2016-06-23", "Brexit vote\n23 Jun 2016"),
                   ("2017-07-10", "Carillion profit warning\n10 Jul 2017")]:
    day = pd.Timestamp(day)
    ax.axvline(day, color="#777777", lw=1)
    ax.text(day - pd.Timedelta(days=7), top * 0.98, label, color="#444444",
            ha="right", va="top")
ax.set_ylim(0, top)
ax.set_ylabel("Distance to default (lower = riskier)")
ax.set_title("Ten days before its profit warning, the model still rated Carillion as very safe",
             loc="left", weight="bold", fontsize=12.5, pad=12)
ax.legend(loc="center left", bbox_to_anchor=(0, 0.36), frameon=False)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", color="#E6E6E6")
ax.set_axisbelow(True)
fig.text(0.01, 0.01, "Merton model, month-end data. Sources: Investing.com, company reports.",
         color="#777777", fontsize=8)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig("comparison.png", dpi=200)
plt.show()
