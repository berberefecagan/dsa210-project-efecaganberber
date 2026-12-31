from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats

folder = Path(__file__).resolve().parent
sels = pd.read_csv(folder / "data" / "processed" / "selections_features.csv")
reports = folder / "reports"

# residual = won (1 or 0) - 1 / odds, below 0 means worse than the odds say
picks = sels[sels["is_repeat_pick"] == 0]
gs = picks[picks["my_team"] == 1]
other = picks[picks["my_team"] == 0]

for name, group in [("Galatasaray", gs), ("other", other)]:
    print(f"{name:<12} n = {len(group):<4} odds say: {group['implied_p'].mean():.3f}  I won: {group['won'].mean():.3f}"
          f"  difference: {group['residual'].mean():.3f}")

# my prediction was "better", so HA is one-sided
t = stats.ttest_ind(gs["residual"], other["residual"], equal_var=False, alternative="greater")
print("Welch t:", round(t.statistic, 3), " df:", round(t.df), " p-value (one-sided):", round(t.pvalue, 3))

ci = stats.ttest_ind(gs["residual"], other["residual"], equal_var=False).confidence_interval(0.95)
print("Galatasaray minus other:", round(gs["residual"].mean() - other["residual"].mean(), 3),
      " 95% CI:", round(ci.low, 3), "to", round(ci.high, 3))

groups = [gs["residual"], other["residual"]]
means = [100 * g.mean() for g in groups]
errors = [100 * stats.sem(g) * stats.t.ppf(0.975, len(g) - 1) for g in groups]
plt.figure(figsize=(7, 5))
plt.axhline(0, color="black", linewidth=1, label="what the odds say")
plt.errorbar([0, 1], means, yerr=errors, fmt="o", markersize=9, capsize=5, label="my result (95% CI)")
plt.xticks([0, 1], [f"Galatasaray matches\nn = {len(gs)}", f"other matches\nn = {len(other)}"])
plt.xlim(-0.5, 1.5)
plt.title("I am not clearly better when Galatasaray plays")
plt.ylabel("Real win rate minus what the odds say\n(percentage points)")
plt.legend()
plt.tight_layout()
plt.savefig(reports / "test_4_galatasaray.png", dpi=300)
