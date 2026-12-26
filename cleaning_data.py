import json
import re
from pathlib import Path

import pandas as pd

root = Path(__file__).resolve().parent
if root.name == "src":
    root = root.parent
raw = root / "data" / "raw"
processed = root / "data" / "processed"
reports = root / "reports"
processed.mkdir(parents=True, exist_ok=True)
reports.mkdir(exist_ok=True)

coupons = pd.read_csv(raw / "coupons.csv", dtype={"coupon_id": str})
sels = pd.read_csv(raw / "selections.csv", dtype={"coupon_id": str, "event_id": str})

coupons["placed_at"] = pd.to_datetime(coupons["placed_at"])
coupons["settled_at"] = pd.to_datetime(coupons["settled_at"])
sels["kickoff"] = pd.to_datetime(sels["kickoff"])

assert coupons["coupon_id"].is_unique
assert sels["coupon_id"].isin(coupons["coupon_id"]).all()
assert (coupons["coupon_id"].map(sels["coupon_id"].value_counts()) == coupons["n_legs"]).all()

# new coupon numbers instead of the real ones
coupons = coupons.sort_values("placed_at").reset_index(drop=True)
coupons["coupon_no"] = range(1, len(coupons) + 1)
new_number = dict(zip(coupons["coupon_id"], coupons["coupon_no"]))
sels["coupon_no"] = sels["coupon_id"].map(new_number)
sels = sels.sort_values(["coupon_no", "sel_no"]).reset_index(drop=True)


def market_group(m):
    if re.search("Seri Skoru|Seri Kazananı|Şampiyon|Yarışı Kim Kazanır|Haftanın Kombosu", m):
        return "outright"
    if m.startswith("Oyuncu"):
        return "player"
    if m.startswith("Hnd."):
        return "handicap"
    if m.startswith(("MS&", "MS &", "1.Y &")):
        return "result_combo"
    if m.startswith("Kalan Süre") or m in ["Maç Sonucu", "Çifte Şans", "1.Y Sonucu", "2.Y Sonucu",
                                           "İlk Yarı/Maç Sonucu", "Uzatma Sonucu", "Turu Kim Geçer?"]:
        return "result"
    if m == "Karşılıklı Gol":
        return "btts"
    if re.search("Toplam Gol|Alt/Üst|Ev. Gol|Dep. Gol|1.Y Gol|Toplam Sayı|En Çok Gol", m):
        return "goals"
    return "special"


sels["market_group"] = sels["market"].apply(market_group)
sels["is_outright"] = (sels["market_group"] == "outright").astype(int)

# there is no league in the data so I use the team names
national = ["ABD", "Almanya", "Arjantin", "Avustralya", "Avusturya", "Belçika", "Bosna Hersek", "Brezilya",
            "Cezayir", "Curaçao", "D. Kongo Cum.", "Ekvador", "Fas", "Fildişi Sahili", "Finlandiya", "Fransa",
            "Gana", "Gürcistan", "Güney Afrika", "Güney Kore", "Haiti", "Hollanda", "Hırvatistan", "Irak",
            "Japonya", "Kanada", "Katar", "Kolombiya", "Litvanya", "Meksika", "Mısır", "Norveç", "Panama",
            "Paraguay", "Polonya", "Portekiz", "Senegal", "Slovenya", "Suudi Arabistan", "Sırbistan", "Tunus",
            "Türkiye", "Türkiye (K)", "Uruguay", "Yeni Zelanda", "Yeşil Burun Adaları", "Yunanistan", "Çekya",
            "Çin", "Özbekistan", "Ürdün", "İngiltere", "İran", "İskoçya", "İspanya", "İsveç", "İsviçre",
            "İtalya (K)"]
turkish = ["Galatasaray", "Fenerbahçe", "Beşiktaş", "Trabzonspor", "Başakşehir", "Samsunspor", "Kasımpaşa",
           "Eyüpspor", "Göztepe", "Alanyaspor", "Kayserispor", "Konyaspor", "Gaziantep", "Gaziantep FK",
           "Antalyaspor", "Rizespor", "Sivasspor", "Adana Demir", "Adanaspor", "Bodrum FK", "Kocaelispor",
           "F. Karagümrük", "Amed Sportif", "Çorum FK", "İstanbulspor", "Pendikspor", "Manisa FK"]

sels["competition_group"] = "foreign_club"
sels.loc[sels["home"].isin(turkish) | sels["away"].isin(turkish), "competition_group"] = "turkish_club"
sels.loc[sels["home"].isin(national) & sels["away"].isin(national), "competition_group"] = "national"
sels.loc[sels["home"].isna(), "competition_group"] = "unknown"

sels[["ft_home", "ft_away"]] = sels["score_ft"].str.extract(r"(\d+)\s*-\s*(\d+)").astype(float)
sels[["ht_home", "ht_away"]] = sels["score_ht"].str.extract(r"(\d+)\s*-\s*(\d+)").astype(float)
sels["implied_p"] = (1 / sels["odds"]).round(4)
sels["won"] = sels["result"].map({"won": 1, "lost": 0})

# same pick in more than one coupon
sels["pick_key"] = sels["event_id"] + "|" + sels["market"] + "|" + sels["pick"]
sels["is_repeat_pick"] = sels["pick_key"].duplicated().astype(int)

# finish time = last match + 2 hours, 2.5 for basketball
hours = sels["sport"].map({"basketball": 2.5}).fillna(2.0)
match_end = sels["kickoff"] + pd.to_timedelta(hours, unit="h")
coupons["settle_time"] = coupons["coupon_no"].map(match_end.groupby(sels["coupon_no"]).max())

# a few live matches ended late, finish time can't be before I played the coupon
early = coupons["settle_time"] <= coupons["placed_at"]
coupons.loc[early, "settle_time"] = coupons["placed_at"] + pd.Timedelta(minutes=30)

guess_error = (coupons["settled_at"] - coupons["settle_time"]).dropna().dt.total_seconds() / 60

by_coupon = sels.groupby("coupon_no")
coupons["won"] = coupons["status"].map({"won": 1, "lost": 0})
coupons["is_system"] = (coupons["coupon_type"] == "system").astype(int)
coupons["has_outright"] = coupons["coupon_no"].map(by_coupon["is_outright"].max())
coupons["main_sport"] = coupons["coupon_no"].map(by_coupon["sport"].agg(lambda x: x.mode()[0]))

# 1 unit = median stake
unit = coupons["stake"].median()
for col in ["stake", "payout", "potential_payout"]:
    coupons[col + "_u"] = (coupons[col] / unit).round(2)
coupons["net_u"] = (coupons["payout_u"] - coupons["stake_u"]).round(2)


def to_number(text):
    return float(text.replace("TL", "").replace(".", "").replace(",", "."))


rows = []
with open(raw / "nesine_raw_transactions.json", encoding="utf-8") as f:
    for page in json.load(f)["pages"]:
        for r in page["resp"]["d"]["aa"]["d"]:
            rows.append([r["tt"], r["t"]["dsc"], r["t"]["cid"], to_number(r["ta"]), to_number(r["trb"])])

tx = pd.DataFrame(rows, columns=["time", "description", "coupon_id", "amount", "balance"])
tx["time"] = pd.to_datetime(tx["time"], format="%d.%m.%Y %H:%M").dt.tz_localize(coupons["placed_at"].dt.tz)
tx["type"] = tx["description"].map({"İddaa Kupon Oynama": "stake", "İddaa Kupon Kazanç": "payout",
                                    "Para Yatırma": "deposit", "Ekspres Para Çekme": "withdraw",
                                    "Kazı Kazan Oynama": "other_game"})
tx["coupon_no"] = tx["coupon_id"].map(new_number).astype("Int64")
tx["amount_u"] = (tx["amount"] / unit).round(2)
tx["balance_after_u"] = (tx["balance"] / unit).round(2)
tx = tx.iloc[::-1].sort_values("time", kind="stable")

coupons["in_tx_window"] = (coupons["placed_at"] >= tx["time"].min()).astype(int)

coupons_clean = coupons[["coupon_no", "placed_at", "settle_time", "coupon_type", "system_desc", "n_legs",
                         "n_columns", "stake_u", "total_odds", "is_live_any", "status", "won", "payout_u",
                         "potential_payout_u", "net_u", "bonus_used", "is_system", "has_outright",
                         "main_sport", "in_tx_window"]]
sels_clean = sels[["coupon_no", "sel_no", "event_id", "sport", "competition_group", "home", "away", "kickoff",
                   "market", "market_group", "pick", "odds", "implied_p", "mbs", "is_live", "result", "won",
                   "score_ft", "score_ht", "ft_home", "ft_away", "ht_home", "ht_away", "is_outright",
                   "pick_key", "is_repeat_pick"]]
tx_clean = tx[["time", "type", "description", "amount_u", "balance_after_u", "coupon_no"]]

coupons_clean.to_csv(processed / "coupons_clean.csv", index=False)
sels_clean.to_csv(processed / "selections_clean.csv", index=False)
tx_clean.to_csv(processed / "transactions_clean.csv", index=False)

# these two stay on my computer
coupons[["coupon_id", "coupon_no"]].to_csv(raw / "id_map.csv", index=False)
with open(raw / "private_meta.json", "w") as f:
    json.dump({"unit_TL": float(unit)}, f)


def counts(col):
    return ", ".join(f"{k}: {v}" for k, v in col.value_counts().items())


missing = ""
for name, table in [("coupons", coupons_clean), ("selections", sels_clean), ("transactions", tx_clean)]:
    for col, n in table.isna().sum().items():
        if n > 0:
            missing += f"| {name} | {col} | {n} |\n"

report = f"""# Cleaning report

Amounts are in units (1 unit = my median stake).

- coupons: {len(coupons_clean)}
- selections: {len(sels_clean)}
- transactions: {len(tx_clean)}
- first coupon: {coupons["placed_at"].min():%d.%m.%Y}, last coupon: {coupons["placed_at"].max():%d.%m.%Y}
- transactions start on {tx["time"].min():%d.%m.%Y} because Nesine only shows the last year ({coupons["in_tx_window"].sum()} coupons are after this date)

## What is in the data
- coupon types: {counts(coupons["coupon_type"])}
- results: {counts(coupons["status"])}
- sports: {counts(sels["sport"])}
- bet groups: {counts(sels["market_group"])}
- match types: {counts(sels["competition_group"])}
- different matches: {sels["event_id"].nunique()}
- repeated picks: {sels["is_repeat_pick"].sum()}

## Finish time of coupons
Nesine does not give this for most coupons, so I used start of the last match + 2 hours (2.5 for basketball).
In {early.sum()} live coupons this was before the time I played, so I used the time I played + 30 minutes.
I compared it with the {len(guess_error)} real payout times I have. The median difference is {guess_error.median():.0f} minutes.

## Missing values
| table | column | missing |
|---|---|---|
{missing}
- home and away are empty for long term bets (series winner, champion etc.)
- final score is empty for those bets and for one match where Nesine shows no score
- there is no half time score for basketball, volleyball and long term bets
- the system coupon has no single total odds, and I left its won column empty
- deposits, withdrawals and other games have no coupon number
- Nesine sends the league empty for every match, so I made competition_group from the team names
"""

with open(reports / "cleaning_report.md", "w", encoding="utf-8") as f:
    f.write(report)
print(report)
