from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

folder = Path(__file__).resolve().parent
sels = pd.read_csv(folder / "data" / "processed" / "selections_features.csv")
reports = folder / "reports"

# residual = won (1 or 0) - 1 / odds, below 0 means worse than the odds say
picks = sels[sels["is_repeat_pick"] == 0]
names = ["low", "middle", "high"]
groups = [picks.loc[picks["odds_bin"] == name, "residual"] for name in names]

for name, group in zip(names, groups):
    print(f"{name:<7} n = {len(group):<4} mean: {group.mean():.3f}  std: {group.std():.3f}")

result = stats.f_oneway(*groups)
print("ANOVA F:", round(result.statistic, 3), " p-value:", round(result.pvalue, 3))

# eta squared = how much of the variation comes from the odds group
total = ((picks["residual"] - picks["residual"].mean()) ** 2).sum()
between = sum(len(g) * (g.mean() - picks["residual"].mean()) ** 2 for g in groups)
print("eta squared:", round(between / total, 4))

means = [100 * g.mean() for g in groups]
errors = [100 * stats.sem(g) * stats.t.ppf(0.975, len(g) - 1) for g in groups]
plt.figure(figsize=(8, 5))
plt.axhline(0, color="black", linewidth=1, label="what the odds say")
plt.errorbar(names, means, yerr=errors, fmt="o", markersize=9, capsize=5, label="my result (95% CI)")
plt.xticks(range(3), [f"{text}\nn = {len(g)}" for text, g in zip(["low (under 1.50)", "middle (1.50 - 2.99)", "high (3.00 and over)"], groups)])
plt.xlim(-0.5, 2.5)
plt.title("I am below the odds by about the same amount in every group")
plt.xlabel("Odds of the pick")
plt.ylabel("Real win rate minus what the odds say\n(percentage points)")
plt.legend()
plt.tight_layout()
plt.savefig(reports / "test_2_odds.png", dpi=300)
