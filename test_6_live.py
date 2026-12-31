from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats

folder = Path(__file__).resolve().parent
sels = pd.read_csv(folder / "data" / "processed" / "selections_features.csv")
reports = folder / "reports"

# residual = won (1 or 0) - 1 / odds, below 0 means worse than the odds say
picks = sels[sels["is_repeat_pick"] == 0]
live = picks[picks["is_live"] == 1]
normal = picks[picks["is_live"] == 0]

for name, group in [("live", live), ("normal", normal)]:
    print(f"{name:<7} n = {len(group):<4} odds say: {group['implied_p'].mean():.3f}  I won: {group['won'].mean():.3f}"
          f"  difference: {group['residual'].mean():.3f}")

# my prediction was "worse", so HA is one-sided
t = stats.ttest_ind(live["residual"], normal["residual"], equal_var=False, alternative="less")
print("Welch t:", round(t.statistic, 3), " df:", round(t.df), " p-value (one-sided):", round(t.pvalue, 3))

ci = stats.ttest_ind(live["residual"], normal["residual"], equal_var=False).confidence_interval(0.95)
print("live minus normal:", round(live["residual"].mean() - normal["residual"].mean(), 3),
      " 95% CI:", round(ci.low, 3), "to", round(ci.high, 3))

groups = [live["residual"], normal["residual"]]
means = [100 * g.mean() for g in groups]
errors = [100 * stats.sem(g) * stats.t.ppf(0.975, len(g) - 1) for g in groups]
plt.figure(figsize=(7, 5))
plt.axhline(0, color="black", linewidth=1, label="what the odds say")
plt.errorbar([0, 1], means, yerr=errors, fmt="o", markersize=9, capsize=5, label="my result (95% CI)")
plt.xticks([0, 1], [f"live bets\nn = {len(live)}", f"normal bets\nn = {len(normal)}"])
plt.xlim(-0.5, 1.5)
plt.title("I see no sign that I am worse at live bets")
plt.ylabel("Real win rate minus what the odds say\n(percentage points)")
plt.legend()
plt.tight_layout()
plt.savefig(reports / "test_6_live.png", dpi=300)
