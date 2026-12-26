from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

folder = Path(__file__).resolve().parent
coupons = pd.read_csv(folder / "data" / "processed" / "coupons_features.csv")
coupons["placed_at"] = pd.to_datetime(coupons["placed_at"])

reports = folder / "reports"
reports.mkdir(exist_ok=True)

# first checks
print("rows and columns:", coupons.shape)
print("duplicated rows:", coupons.duplicated().sum())
missing = coupons.isna().sum()
print("missing values:")
print(missing[missing > 0])

# summary numbers
print(coupons[["stake_u", "total_odds", "n_legs", "net_u"]].describe().round(2))
print("total stake:", round(coupons["stake_u"].sum(), 1), "units")
print("total net:", round(coupons["net_u"].sum(), 1), "units")
print("net / stake:", round(100 * coupons["net_u"].sum() / coupons["stake_u"].sum(), 1), "%")

# very big stakes
z = (coupons["stake_u"] - coupons["stake_u"].mean()) / coupons["stake_u"].std()
coupons["balance"] = coupons["net_u"].cumsum()
big = coupons[z > 3]
print("coupons with z-score above 3:")
print(big[["coupon_no", "stake_u", "total_odds", "status", "net_u"]])
print("net of these coupons:", round(big["net_u"].sum(), 1), "units")

# national team tournaments
eurobasket = (pd.Timestamp("2025-08-27", tz="Europe/Istanbul"), pd.Timestamp("2025-09-15", tz="Europe/Istanbul"))
world_cup = (pd.Timestamp("2026-06-11", tz="Europe/Istanbul"), pd.Timestamp("2026-07-20", tz="Europe/Istanbul"))
print("coupons during EuroBasket:", coupons["placed_at"].between(*eurobasket).sum())
print("coupons during World Cup:", coupons["placed_at"].between(*world_cup).sum())

# 1) money over time
plt.figure(figsize=(10, 5))
plt.axvspan(*eurobasket, color="gray", alpha=0.25, label="EuroBasket 2025 and World Cup 2026")
plt.axvspan(*world_cup, color="gray", alpha=0.25)
plt.plot(coupons["placed_at"], coupons["balance"], drawstyle="steps-post")
plt.scatter(big["placed_at"], big["balance"], color="darkorange", edgecolor="black", zorder=3, label="very big stakes (z-score above 3)")
plt.axhline(0, color="gray", linewidth=1)
plt.title("Six very big coupons make up half of my total loss")
plt.xlabel("Date")
plt.ylabel("Total net (units)")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(reports / "eda_1_balance.png", dpi=300)

# 2) when I play
days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
by_day = coupons["weekday"].value_counts().reindex(days)
by_hour = coupons["hour"].value_counts().reindex(range(24), fill_value=0)

fig, ax = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True)
ax[0].bar([d[:3] for d in days], by_day)
ax[0].set_title("I play most on weekends")
ax[0].set_ylabel("Number of coupons")
ax[1].bar(by_hour.index, by_hour)
ax[1].set_title("I play most in the afternoon and evening")
ax[1].set_xlabel("Hour of the day")
ax[1].set_xticks(range(0, 24, 3))
plt.tight_layout()
plt.savefig(reports / "eda_2_when.png", dpi=300)

# 3) how much I stake
q1 = coupons["stake_u"].quantile(0.25)
q3 = coupons["stake_u"].quantile(0.75)
limit = q3 + 1.5 * (q3 - q1)
print("stake mean:", round(coupons["stake_u"].mean(), 2), " median:", round(coupons["stake_u"].median(), 2), " IQR:", round(q3 - q1, 2))
print("stakes above", round(limit, 2), "units (outliers):", (coupons["stake_u"] > limit).sum())

fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
ax[0].hist(coupons["stake_u"], bins=25, edgecolor="white")
ax[0].axvline(coupons["stake_u"].mean(), color="black", linestyle="--", label="mean")
ax[0].axvline(coupons["stake_u"].median(), color="black", label="median")
ax[0].set_title("Most stakes are small, a few are very big")
ax[0].set_xlabel("Stake (units)")
ax[0].set_ylabel("Number of coupons")
ax[0].legend()
ax[1].boxplot(coupons["stake_u"])
ax[1].set_xticks([])
ax[1].set_title("Boxplot of stakes")
ax[1].set_ylabel("Stake (units)")
plt.tight_layout()
plt.savefig(reports / "eda_3_stakes.png", dpi=300)

# 4) stake and odds, log scale because both have a long right tail
rho = coupons["stake_u"].corr(coupons["total_odds"], method="spearman")
print("Spearman correlation of stake and odds:", round(rho, 2))

plt.figure(figsize=(8, 5))
plt.scatter(coupons["total_odds"], coupons["stake_u"], alpha=0.5)
plt.xscale("log")
plt.yscale("log")
plt.xticks([2, 5, 10, 20, 50, 100], [2, 5, 10, 20, 50, 100])
plt.yticks([0.2, 0.5, 1, 2, 5, 10], [0.2, 0.5, 1, 2, 5, 10])
plt.title("I stake less when the odds are higher")
plt.xlabel("Total odds of the coupon (log scale)")
plt.ylabel("Stake (units, log scale)")
plt.tight_layout()
plt.savefig(reports / "eda_4_stake_odds.png", dpi=300)

print("4 charts saved in the reports folder")
