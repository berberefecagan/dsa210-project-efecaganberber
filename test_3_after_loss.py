from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

folder = Path(__file__).resolve().parent
coupons = pd.read_csv(folder / "data" / "processed" / "coupons_features.csv")
reports = folder / "reports"

# stake_ratio = my stake / median of my last 10 stakes
data = coupons.dropna(subset=["prev_result", "stake_ratio"])
after_loss = data.loc[data["prev_result"] == "lost", "stake_ratio"]
after_win = data.loc[data["prev_result"] == "won", "stake_ratio"]

print("coupons after a loss:", len(after_loss), " median:", round(after_loss.median(), 2), " mean:", round(after_loss.mean(), 2))
print("coupons after a win:", len(after_win), " median:", round(after_win.median(), 2), " mean:", round(after_win.mean(), 2))

# stakes are skewed, so the main test is Mann-Whitney U
u = stats.mannwhitneyu(after_loss, after_win, alternative="two-sided")
print("Mann-Whitney U:", u.statistic, " p-value:", round(u.pvalue, 3))

# Welch t-test to see if the means say the same thing
t = stats.ttest_ind(after_loss, after_win, equal_var=False)
ci = t.confidence_interval(0.95)
print("Welch t-test p-value:", round(t.pvalue, 3))
print("difference of means:", round(after_loss.mean() - after_win.mean(), 2),
      " 95% CI:", round(ci.low, 2), "to", round(ci.high, 2))

rng = np.random.default_rng(210)
plt.figure(figsize=(8, 5))
plt.boxplot([after_loss, after_win], widths=0.5, showfliers=False, medianprops={"color": "black", "linewidth": 2})
for i, (group, color) in enumerate([(after_loss, "darkorange"), (after_win, "tab:blue")], start=1):
    plt.scatter(i + rng.uniform(-0.15, 0.15, len(group)), group, color=color, alpha=0.5)
plt.axhline(1, color="gray", linestyle="--", linewidth=1)
plt.yscale("log")
plt.yticks([0.1, 0.25, 0.5, 1, 2, 4, 8, 16], [0.1, 0.25, 0.5, 1, 2, 4, 8, 16])
plt.xticks([1, 2], [f"after a loss\nn = {len(after_loss)}", f"after a win\nn = {len(after_win)}"])
plt.title("I see no difference in my stakes after a loss and after a win")
plt.ylabel("Stake compared to my usual stake (log scale)")
plt.tight_layout()
plt.savefig(reports / "test_3_after_loss.png", dpi=300)
