from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

folder = Path(__file__).resolve().parent
coupons = pd.read_csv(folder / "data" / "processed" / "coupons_features.csv")
reports = folder / "reports"

# only coupons I played after a loss, stake_ratio = my stake / median of my last 10 stakes
data = coupons[coupons["prev_result"] == "lost"].dropna(subset=["stake_ratio"])
near = data.loc[data["prev_near_miss"] == 1, "stake_ratio"]
other = data.loc[data["prev_near_miss"] == 0, "stake_ratio"]

print("after losing by one match:", len(near), " median:", round(near.median(), 2), " mean:", round(near.mean(), 2))
print("after other losses:", len(other), " median:", round(other.median(), 2), " mean:", round(other.mean(), 2))

# stakes are skewed, so the main test is Mann-Whitney U
u = stats.mannwhitneyu(near, other, alternative="two-sided")
print("Mann-Whitney U:", u.statistic, " p-value:", round(u.pvalue, 3))
print("chance that a stake after losing by one match is the higher one:", round(u.statistic / (len(near) * len(other)), 2))
print("limit with Bonferroni for 7 tests:", round(0.05 / 7, 4))

# Welch t-test to see if the means say the same thing
t = stats.ttest_ind(near, other, equal_var=False)
ci = t.confidence_interval(0.95)
print("Welch t-test p-value:", round(t.pvalue, 3))
print("difference of means:", round(near.mean() - other.mean(), 2),
      " 95% CI:", round(ci.low, 2), "to", round(ci.high, 2))

rng = np.random.default_rng(210)
plt.figure(figsize=(8, 5))
plt.boxplot([near, other], widths=0.5, showfliers=False, medianprops={"color": "black", "linewidth": 2})
for i, (group, color) in enumerate([(near, "darkorange"), (other, "tab:blue")], start=1):
    plt.scatter(i + rng.uniform(-0.15, 0.15, len(group)), group, color=color, alpha=0.5)
plt.axhline(1, color="gray", linestyle="--", linewidth=1)
plt.yscale("log")
plt.yticks([0.1, 0.25, 0.5, 1, 2, 4, 8, 16], [0.1, 0.25, 0.5, 1, 2, 4, 8, 16])
plt.xticks([1, 2], [f"after losing by one match\nn = {len(near)}", f"after other losses\nn = {len(other)}"])
plt.title("After losing by one match my stakes are a bit higher, but the evidence is weak")
plt.ylabel("Stake compared to my usual stake (log scale)")
plt.tight_layout()
plt.savefig(reports / "test_7_near_miss.png", dpi=300)
