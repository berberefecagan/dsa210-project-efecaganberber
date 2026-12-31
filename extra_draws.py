from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import cohen_kappa_score

folder = Path(__file__).resolve().parent
sels = pd.read_csv(folder / "data" / "processed" / "selections_features.csv")
reports = folder / "reports"

# only 1 / X / 2 picks in football
picks = sels[(sels["is_repeat_pick"] == 0) & (sels["sport"] == "football") & (sels["market"] == "Maç Sonucu")
             & sels["pick"].isin(["1", "X", "2"])].copy()
picks["real"] = np.select([picks["ft_home"] > picks["ft_away"], picks["ft_home"] == picks["ft_away"]], ["1", "X"], "2")

order = ["1", "X", "2"]
mine = picks["pick"].value_counts().reindex(order)
real = picks["real"].value_counts().reindex(order)
print("matches:", len(picks))
print("my picks:    ", mine.to_dict())
print("real results:", real.to_dict())

# chi-square goodness of fit: do my picks have the same 1 / X / 2 shares as the real results
chi = stats.chisquare(mine, real)
print("chi-square:", round(chi.statistic, 2), " df: 2  p-value:", f"{chi.pvalue:.5f}")

# Cohen's kappa: do my picks agree with the results more than chance
print("I was right in", (picks["pick"] == picks["real"]).sum(), "matches")
print("Cohen's kappa:", round(cohen_kappa_score(picks["pick"], picks["real"]), 2))

x = np.arange(3)
plt.figure(figsize=(8, 5))
plt.bar_label(plt.bar(x - 0.2, real, width=0.38, color="lightgray", label="real results"))
plt.bar_label(plt.bar(x + 0.2, mine, width=0.38, color="darkorange", label="my picks"))
plt.xticks(x, ["home win (1)", "draw (X)", "away win (2)"])
plt.title("I almost never pick a draw")
plt.ylabel("Number of matches")
plt.legend()
plt.tight_layout()
plt.savefig(reports / "extra_draws.png", dpi=300)
