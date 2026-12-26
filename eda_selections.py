from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

folder = Path(__file__).resolve().parent
coupons = pd.read_csv(folder / "data" / "processed" / "coupons_features.csv")
sels = pd.read_csv(folder / "data" / "processed" / "selections_features.csv")
reports = folder / "reports"

# I sometimes play the same pick in more than one coupon, count it once
sels = sels[sels["is_repeat_pick"] == 0].copy()
print("different picks:", len(sels))
print("odds say I should win:", round(100 * sels["implied_p"].mean(), 1), "%")
print("I really won:", round(100 * sels["won"].mean(), 1), "%")


def summary(column):
    table = sels.groupby(column, observed=True).agg(n=("won", "size"), won=("won", "mean"), implied=("implied_p", "mean"))
    table["gap"] = table["won"] - table["implied"]
    table["se"] = np.sqrt(table["won"] * (1 - table["won"]) / table["n"])
    return table


# 5) win rate for each odds range
labels = ["1.00-1.29", "1.30-1.49", "1.50-1.74", "1.75-2.24", "2.25-2.99", "3.00+"]
sels["odds_range"] = pd.cut(sels["odds"], [1, 1.3, 1.5, 1.75, 2.25, 3, 100], right=False, labels=labels)
by_odds = summary("odds_range")
print(by_odds.round(2))

x = np.arange(len(by_odds))
plt.figure(figsize=(9, 5))
plt.plot(x, 100 * by_odds["implied"], "o--", color="gray", label="what the odds say (1 / odds)")
plt.errorbar(x, 100 * by_odds["won"], yerr=100 * by_odds["se"], fmt="o", capsize=4, label="what I really won (± 1 standard error)")
plt.xticks(x, [f"{name}\nn = {n}" for name, n in zip(by_odds.index, by_odds["n"])])
plt.ylim(0, 100)
plt.title("I win less often than the odds say")
plt.xlabel("Odds of the pick")
plt.ylabel("Win rate (%)")
plt.legend()
plt.tight_layout()
plt.savefig(reports / "eda_5_odds.png", dpi=300)

# 6) bet types
names = {"result": "match result", "result_combo": "result + goals", "goals": "total goals / points", "handicap": "handicap",
         "player": "player", "btts": "both teams score", "outright": "long term (champion etc.)", "special": "special"}
sels["bet_type"] = sels["market_group"].map(names)
by_type = summary("bet_type").sort_values("gap")
print(by_type.round(2))

plt.figure(figsize=(9, 5))
plt.barh([f"{name} (n = {n})" for name, n in zip(by_type.index, by_type["n"])], 100 * by_type["gap"],
         xerr=100 * by_type["se"], capsize=3, color="lightsteelblue", ecolor="black")
plt.axvline(0, color="black", linewidth=1)
plt.title("Total goals is the only bet type where I did better than the odds")
plt.xlabel("Real win rate minus what the odds say (percentage points, ± 1 standard error)")
plt.tight_layout()
plt.savefig(reports / "eda_6_bet_types.png", dpi=300)

# 7) how close were my lost coupons
lost = coupons[(coupons["status"] == "lost") & (coupons["n_legs"] > 1)]
counts = lost["lost_legs"].value_counts().sort_index()
print("lost coupons with 2 or more matches:", len(lost))
print("lost because of one match:", counts[1], "=", round(100 * counts[1] / len(lost)), "%")

plt.figure(figsize=(8, 4.5))
bars = plt.bar(counts.index, counts, color=["darkorange"] + ["lightgray"] * (len(counts) - 1))
plt.bar_label(bars)
plt.ylim(0, 55)
plt.title("44% of my lost combo coupons were lost because of one match")
plt.xlabel("Number of wrong matches in the coupon")
plt.ylabel("Number of coupons")
plt.tight_layout()
plt.savefig(reports / "eda_7_near_miss.png", dpi=300)

# 8) number of matches in a coupon (without the system coupon, it has no single total odds)
normal = coupons[coupons["is_system"] == 0].copy()
normal["expected"] = 1 / normal["total_odds"]
normal["size"] = normal["n_legs"].clip(upper=5)
by_size = normal.groupby("size").agg(n=("won", "size"), won=("won", "sum"), expected=("expected", "sum"))
print(by_size.round(1))
print("Spearman correlation of number of matches and stake:",
      round(coupons["n_legs"].corr(coupons["stake_u"], method="spearman"), 2))

x = np.arange(len(by_size))
plt.figure(figsize=(9, 5))
plt.bar_label(plt.bar(x - 0.2, by_size["expected"], width=0.38, color="lightgray", label="wins the odds say"), fmt="%.1f")
plt.bar_label(plt.bar(x + 0.2, by_size["won"], width=0.38, label="my real wins"), fmt="%d")
plt.xticks(x, [f"{name}\nn = {n}" for name, n in zip(["1", "2", "3", "4", "5 or more"], by_size["n"])])
plt.title("I have never won a coupon with 5 or more matches")
plt.xlabel("Number of matches in the coupon")
plt.ylabel("Number of won coupons")
plt.legend()
plt.tight_layout()
plt.savefig(reports / "eda_8_coupon_size.png", dpi=300)

print("4 charts saved in the reports folder")
