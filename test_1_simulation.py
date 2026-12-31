from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

folder = Path(__file__).resolve().parent
coupons = pd.read_csv(folder / "data" / "processed" / "coupons_features.csv")
sels = pd.read_csv(folder / "data" / "processed" / "selections_features.csv")
reports = folder / "reports"
rng = np.random.default_rng(210)

# H0: every pick wins with probability 1 / odds
picks = sels[sels["is_repeat_pick"] == 0].reset_index(drop=True)
p = 1 / picks["odds"].to_numpy()
my_wins = picks["won"].sum()

random_wins = (rng.random((10000, len(picks))) < p).sum(axis=1)
expected = p.sum()
as_far = (np.abs(random_wins - expected) >= abs(my_wins - expected)).sum()

print("picks:", len(picks))
print("wins if H0 is true:", round(expected, 1))
print("my wins:", my_wins)
print("random tries as far from it as me:", as_far, "of 10000")
print("p-value:", as_far / 10000)

gap = picks["residual"].mean()
error = stats.sem(picks["residual"]) * stats.t.ppf(0.975, len(picks) - 1)
print(f"win rate minus what the odds say: {gap:.3f}  95% CI: {gap - error:.3f} to {gap + error:.3f}")

# Nesine keeps a share in the odds, so the real chances are lower than 1 / odds
for share in [0.05, 0.10, 0.15]:
    wins = (rng.random((10000, len(picks))) < p * (1 - share)).sum(axis=1)
    exp = (p * (1 - share)).sum()
    print(f"if Nesine's share is {share:.0%}: expected wins {exp:.0f}, p-value",
          np.mean(np.abs(wins - exp) >= abs(my_wins - exp)))

# 1000 random Efes play my coupons with my stakes
normal = coupons[coupons["is_system"] == 0].sort_values("coupon_no").reset_index(drop=True)
won_pick = rng.random((1000, len(picks))) < p
position = {key: i for i, key in enumerate(picks["pick_key"])}

nets = np.zeros((1000, len(normal)))
for i, row in normal.iterrows():
    legs = [position[key] for key in sels.loc[sels["coupon_no"] == row["coupon_no"], "pick_key"]]
    coupon_won = won_pick[:, legs].all(axis=1)
    nets[:, i] = np.where(coupon_won, row["stake_u"] * (row["total_odds"] - 1), -row["stake_u"])

paths = nets.cumsum(axis=1)
my_path = normal["net_u"].cumsum()
print("my result:", round(my_path.iloc[-1], 1), "units")
print("middle random Efe:", round(np.median(paths[:, -1]), 1), "units")
worse = (paths[:, -1] < my_path.iloc[-1]).sum()
print("random Efes who lost more than me:", worse, "of 1000")

plt.figure(figsize=(10, 5.5))
plt.plot(normal["coupon_no"], paths.T, color="gray", alpha=0.05, linewidth=0.7)
plt.plot([], [], color="gray", label="1000 random Efes")
plt.plot(normal["coupon_no"], np.median(paths, axis=0), color="black", linestyle="--", label="middle random Efe")
plt.plot(normal["coupon_no"], my_path, color="darkorange", linewidth=2.5, label="me")
plt.axhline(0, color="black", linewidth=0.8)
plt.title(f"Only {worse} of 1000 random Efes lost more than me")
plt.xlabel("Coupon number")
plt.ylabel("Total net (units)")
plt.legend(loc="upper left")
plt.tight_layout()
plt.savefig(reports / "test_1_random_efes.png", dpi=300)
