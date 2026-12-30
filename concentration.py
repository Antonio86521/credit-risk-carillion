import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from scipy.stats import norm

PD, LGD = 0.01, 0.40          # every loan: 1% chance of default, 40% loss if it does
CONFIDENCE = 0.999            # the level Basel uses
SIMULATIONS = 1_000_000
LOANS = [10, 20, 50, 100, 200, 500, 1000, 2000]

rho = 0.12 + 0.12 * np.exp(-50 * PD)     # Basel correlation


def basel():
    """Basel capital for a one-year loan, as a share of the loan."""
    stressed_pd = norm.cdf((norm.ppf(PD) + np.sqrt(rho) * norm.ppf(CONFIDENCE)) / np.sqrt(1 - rho))
    return LGD * (stressed_pd - PD)


def simulate(n_loans):
    """Same total lending, split equally across n_loans borrowers."""
    rng = np.random.default_rng(42)
    economy = rng.standard_normal(SIMULATIONS)
    pd_given_economy = norm.cdf((norm.ppf(PD) - np.sqrt(rho) * economy) / np.sqrt(1 - rho))
    loss = LGD * rng.binomial(n_loans, pd_given_economy) / n_loans
    return np.quantile(loss, CONFIDENCE) - loss.mean()


formula = basel()
results = [simulate(n) for n in LOANS]

print(f"Basel formula: {formula:.2%}\n")
print("Loans   Simulated   vs Basel")
for n, r in zip(LOANS, results):
    print(f"{n:>5}   {r:>8.2%}   {r / formula:>6.2f}x")

# Chart
fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot(LOANS, results, color="#1B6CA8", lw=2.5, marker="o", ms=6)
ax.axhline(formula, color="#777777", lw=1.5, ls="--")
ax.text(LOANS[0], formula - 0.003, f"Basel formula: {formula:.1%}", color="#444444", va="top")
ax.annotate(f"{results[0]:.1%}", (LOANS[0], results[0]), xytext=(10, 0),
            textcoords="offset points", va="center", color="#222222", weight="bold")
ax.annotate(f"{results[-1]:.1%}", (LOANS[-1], results[-1]), xytext=(0, 9),
            textcoords="offset points", ha="center", color="#222222", weight="bold")
ax.set_xscale("log")
ax.set_xticks(LOANS, [f"{n:,}" for n in LOANS])
ax.minorticks_off()
ax.set_ylim(0, max(results) * 1.15)
ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
ax.set_xlabel("Number of loans (total lending stays the same)")
ax.set_ylabel("Capital needed, % of lending")
ax.set_title(f"With only 10 loans, a bank needs {results[0] / formula:.1f} times the capital Basel asks for",
             loc="left", weight="bold", fontsize=13, pad=12)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", color="#E6E6E6")
ax.set_axisbelow(True)
fig.text(0.01, 0.01, "Simulated losses at 99.9% confidence, less expected loss. PD 1%, LGD 40%, one-year loans.",
         color="#777777", fontsize=8)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig("concentration.png", dpi=200)
plt.show()
