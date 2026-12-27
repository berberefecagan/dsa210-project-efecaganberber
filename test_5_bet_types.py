from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats

folder = Path(__file__).resolve().parent
sels = pd.read_csv(folder / "data" / "processed" / "selections_features.csv")
reports = folder / "reports"

# residual = won (1 or 0) - 1 / odds, below 0 means worse than the odds say
picks = sels[sels["is_repeat_pick"] == 0].copy()
names = {"result": "match result", "result_combo": "result + goals", "goals": "total goals / points", "handicap": "handicap",
         "player": "player", "btts": "both teams score", "outright": "long term", "special": "special"}
picks["bet_type"] = picks["market_group"].map(names)

table = picks.groupby("bet_type")["residual"].agg(["size", "mean", "sem"]).sort_values("mean")
print(table.round(3))

groups = [picks.loc[picks["bet_type"] == name, "residual"] for name in table.index]
result = stats.f_oneway(*groups)
print("ANOVA F:", round(result.statistic, 3), " p-value:", round(result.pvalue, 3))

total = ((picks["residual"] - picks["residual"].mean()) ** 2).sum()
between = sum(len(g) * (g.mean() - picks["residual"].mean()) ** 2 for g in groups)
print("eta squared:", round(between / total, 3))

errors = 100 * table["sem"] * stats.t.ppf(0.975, table["size"] - 1)
colors = ["darkorange" if name == "match result" else "tab:blue" for name in table.index]
plt.figure(figsize=(9, 5))
plt.axvline(0, color="black", linewidth=1)
plt.errorbar(100 * table["mean"], range(len(table)), xerr=errors, fmt="none", ecolor="gray", capsize=4)
plt.scatter(100 * table["mean"], range(len(table)), c=colors, s=70, zorder=3)
plt.yticks(range(len(table)), [f"{name} (n = {n})" for name, n in zip(table.index, table["size"])])
plt.title("I see no clear difference between bet types")
plt.xlabel("Real win rate minus what the odds say (percentage points, 95% CI)")
plt.tight_layout()
plt.savefig(reports / "test_5_bet_types.png", dpi=300)
