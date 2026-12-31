from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import GridSearchCV
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

folder = Path(__file__).resolve().parent
sels = pd.read_csv(folder / "data" / "processed" / "selections_features.csv")
coupons = pd.read_csv(folder / "data" / "processed" / "coupons_features.csv")
reports = folder / "reports"

# target: 1 = the pick won, only things I knew before the match are used as features
picks = sels[sels["is_repeat_pick"] == 0].merge(coupons[["coupon_no", "n_legs", "hour", "prev_result"]], on="coupon_no")
picks["after_loss"] = (picks["prev_result"] == "lost").astype(int)
num_cols = ["implied_p", "n_legs", "hour", "is_live", "my_team", "after_loss"]
cat_cols = ["market_group", "sport", "competition_group"]

# train on the older 80%, test on the newest 20%
picks = picks.sort_values(["coupon_no", "sel_no"])
cut = int(len(picks) * 0.8)
train, test = picks[:cut], picks[cut:]
X_train, y_train = train[num_cols + cat_cols], train["won"]
X_test, y_test = test[num_cols + cat_cols], test["won"]
print("train:", len(train), " test:", len(test), " won in test:", round(y_test.mean(), 2))

prep = ColumnTransformer([("num", StandardScaler(), num_cols), ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols)])
models = {
    "Logistic regression": (LogisticRegression(max_iter=1000), {"model__C": [0.01, 0.1, 1, 10]}),
    "k-NN": (KNeighborsClassifier(), {"model__n_neighbors": [5, 15, 25, 35, 45]}),
    "Decision tree": (DecisionTreeClassifier(random_state=42), {"model__max_depth": [2, 3, 5, 8], "model__min_samples_leaf": [1, 10, 20]}),
    "Random forest": (RandomForestClassifier(n_estimators=300, random_state=42), {"model__max_depth": [2, 4, 8], "model__min_samples_leaf": [1, 10]}),
}

rows = []


def add_row(name, cv, pred):
    rows.append({"model": name, "cv accuracy": cv, "test accuracy": accuracy_score(y_test, pred),
                 "precision": precision_score(y_test, pred), "recall": recall_score(y_test, pred), "f1": f1_score(y_test, pred)})


# baselines
add_row("Always say won", y_train.mean(), np.ones(len(y_test)))
add_row("Only the odds", accuracy_score(y_train, train["implied_p"] > 0.5), (test["implied_p"] > 0.5).astype(int))

predictions = {}
for name, (model, grid) in models.items():
    search = GridSearchCV(Pipeline([("prep", prep), ("model", model)]), grid, cv=5, scoring="accuracy")
    search.fit(X_train, y_train)
    predictions[name] = search.predict(X_test)
    add_row(name, search.best_score_, predictions[name])
    print(name, search.best_params_)

table = pd.DataFrame(rows).set_index("model")
print(table.round(2).to_string())

# the best cross-validation score decides the model, not the test score
best = table.loc[list(models), "cv accuracy"].idxmax()
print("chosen model:", best)
print("confusion matrix (rows: real lost / won, columns: predicted lost / won)")
matrix = confusion_matrix(y_test, predictions[best])
print(matrix)

acc = table["test accuracy"].iloc[::-1]
error = 1.96 * np.sqrt(acc * (1 - acc) / len(y_test))
colors = ["tab:blue" if name in models else "gray" for name in acc.index]
fig, ax = plt.subplots(1, 2, figsize=(13, 5), width_ratios=[1.6, 1])
ax[0].errorbar(100 * acc, range(len(acc)), xerr=100 * error, fmt="none", ecolor="gray", capsize=4)
ax[0].scatter(100 * acc, range(len(acc)), c=colors, s=80, zorder=3)
ax[0].axvline(100 * table.loc["Only the odds", "test accuracy"], color="black", linestyle="--", linewidth=1)
ax[0].set_yticks(range(len(acc)), acc.index)
ax[0].set_xlabel("Accuracy on the newest 82 picks (%, 95% CI)")
ax[0].set_title("No model is clearly better than just looking at the odds")
ax[1].imshow(matrix, cmap="Blues", vmin=0, vmax=60)
for i in range(2):
    for j in range(2):
        ax[1].text(j, i, matrix[i, j], ha="center", va="center", fontsize=16)
ax[1].set_xticks([0, 1], ["lost", "won"])
ax[1].set_yticks([0, 1], ["lost", "won"])
ax[1].set_xlabel("Predicted")
ax[1].set_ylabel("Real")
ax[1].set_title(f"Confusion matrix of {best.lower()}")
plt.tight_layout()
plt.savefig(reports / "ml_1_classification.png", dpi=300)
