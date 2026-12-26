from pathlib import Path

import pandas as pd

folder = Path(__file__).resolve().parent / "data" / "processed"

coupons = pd.read_csv(folder / "coupons_clean.csv", parse_dates=["placed_at", "settle_time"])
sels = pd.read_csv(folder / "selections_clean.csv", parse_dates=["kickoff"])
tx = pd.read_csv(folder / "transactions_clean.csv", parse_dates=["time"])

# selections
sels["residual"] = sels["won"] - sels["implied_p"]
sels["odds_bin"] = pd.cut(sels["odds"], [1, 1.5, 3, 100], right=False, labels=["low", "middle", "high"])
# the weekly special bet was also on a Galatasaray match
sels["my_team"] = ((sels["home"] == "Galatasaray") | (sels["away"] == "Galatasaray")
                   | (sels["market"] == "Haftanın Kombosu")).astype(int)

# near miss = coupon lost because of only one match
lost_legs = (sels["won"] == 0).groupby(sels["coupon_no"]).sum()
coupons["lost_legs"] = coupons["coupon_no"].map(lost_legs)
coupons["near_miss"] = ((coupons["lost_legs"] == 1) & (coupons["n_legs"] > 1)
                        & (coupons["status"] == "lost")).astype(int)

# a coupon is lost when its first match is lost, so I know the result before the last match
hours = sels["sport"].map({"basketball": 2.5}).fillna(2.0)
sels["match_end"] = sels["kickoff"] + pd.to_timedelta(hours, unit="h")
first_loss = sels[sels["won"] == 0].groupby("coupon_no")["match_end"].min()
coupons["known_at"] = coupons["settle_time"]
lost = coupons["status"] == "lost"
coupons.loc[lost, "known_at"] = coupons["coupon_no"].map(first_loss)
early = coupons["known_at"] <= coupons["placed_at"]
coupons.loc[early, "known_at"] = coupons["placed_at"] + pd.Timedelta(minutes=30)

# last result I knew when I played each coupon
results = coupons[coupons["is_system"] == 0].sort_values(["known_at", "coupon_no"])
prev_result, prev_near_miss, loss_streak = [], [], []
for time in coupons["placed_at"]:
    known = results[results["known_at"] <= time]
    if len(known) == 0:
        prev_result.append(None)
        prev_near_miss.append(None)
        loss_streak.append(0)
        continue
    prev_result.append(known["status"].iloc[-1])
    prev_near_miss.append(known["near_miss"].iloc[-1])
    streak = 0
    for status in known["status"].iloc[::-1]:
        if status == "won":
            break
        streak += 1
    loss_streak.append(streak)

coupons["prev_result"] = prev_result
coupons["prev_near_miss"] = prev_near_miss
coupons["loss_streak"] = loss_streak

# stake compared to my last 10 coupons
coupons["stake_ratio"] = (coupons["stake_u"] / coupons["stake_u"].shift(1).rolling(10, min_periods=3).median()).round(2)

# time
coupons["hours_since_prev"] = (coupons["placed_at"].diff().dt.total_seconds() / 3600).round(2)
coupons["session"] = (coupons["hours_since_prev"] > 3).cumsum() + 1
coupons["hour"] = coupons["placed_at"].dt.hour
coupons["weekday"] = coupons["placed_at"].dt.day_name()
coupons["is_night"] = (coupons["hour"] < 5).astype(int)

deposits = tx.loc[tx["type"] == "deposit", ["time"]].rename(columns={"time": "last_deposit"})
coupons = pd.merge_asof(coupons, deposits, left_on="placed_at", right_on="last_deposit")
coupons["days_since_deposit"] = ((coupons["placed_at"] - coupons["last_deposit"]).dt.total_seconds() / 86400).round(1)

coupons["my_team"] = coupons["coupon_no"].map(sels.groupby("coupon_no")["my_team"].max())

coupons.drop(columns="last_deposit").to_csv(folder / "coupons_features.csv", index=False)
sels.drop(columns="match_end").to_csv(folder / "selections_features.csv", index=False)

print("coupons:", len(coupons), " selections:", len(sels))
print("after a loss:", (coupons["prev_result"] == "lost").sum())
print("after a win:", (coupons["prev_result"] == "won").sum())
print("near miss coupons:", coupons["near_miss"].sum())
print("Galatasaray selections:", sels["my_team"].sum())
print("night coupons:", coupons["is_night"].sum())
