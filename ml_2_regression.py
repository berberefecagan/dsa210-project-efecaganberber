from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LassoCV, LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

folder = Path(__file__).resolve().parent
coupons = pd.read_csv(folder / "data" / "processed" / "coupons_features.csv")
reports = folder / "reports"

# target: log of my stake, because a few stakes are very big
data = coupons.dropna(subset=["total_odds", "stake_ratio", "prev_result"]).copy()
data["log_stake"] = np.log(data["stake_u"])
data["log usual stake"] = np.log(data["stake_u"] / data["stake_ratio"])
data["log odds"] = np.log(data["total_odds"])
data["number of matches"] = data["n_legs"]
data["live bet"] = data["is_live_any"]
data["Galatasaray"] = data["my_team"]
data["after a loss"] = (data["prev_result"] == "lost").astype(int)
data["losses in a row"] = data["loss_streak"]
data["log hours since last coupon"] = np.log(data["hours_since_prev"] + 1)
data["hour of the day"] = data["hour"]
data["weekend"] = data["weekday"].isin(["Saturday", "Sunday"]).astype(int)
features = ["log usual stake", "log odds", "number of matches", "live bet", "Galatasaray", "after a loss",
            "losses in a row", "log hours since last coupon", "hour of the day", "weekend"]

# train on the older 80%, test on the newest 20%
cut = int(len(data) * 0.8)
train, test = data[:cut], data[cut:]
X_train, y_train = train[features], train["log_stake"]
X_test, y_test = test[features], test["log_stake"]
print("train:", len(train), " test:", len(test))

models = {
    "Always the mean": DummyRegressor(),
    "Linear regression": make_pipeline(StandardScaler(), LinearRegression()),
    "Lasso": make_pipeline(StandardScaler(), LassoCV(cv=5, random_state=42)),
}
rows = []
for name, model in models.items():
    cv = -cross_val_score(model, X_train, y_train, cv=5, scoring="neg_root_mean_squared_error").mean()
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    rows.append({"model": name, "cv RMSE": cv, "test MAE": mean_absolute_error(y_test, pred),
                 "test RMSE": mean_squared_error(y_test, pred) ** 0.5, "test R2": r2_score(y_test, pred)})
print(pd.DataFrame(rows).set_index("model").round(2).to_string())

coefs = pd.DataFrame({name: models[name][-1].coef_ for name in ["Linear regression", "Lasso"]}, index=features)
print(coefs.round(3).to_string())
print("lasso alpha:", round(models["Lasso"][-1].alpha_, 3))

# some features move together, so their coefficients share the effect
corr = train[features].corr(method="spearman")
print("after a loss and losses in a row:", round(corr.loc["after a loss", "losses in a row"], 2))
print("log odds and number of matches:", round(corr.loc["log odds", "number of matches"], 2))

# chart: what moves my stake, and the errors of the model
lasso = models["Lasso"]
residuals = y_test - lasso.predict(X_test)
effect = 100 * (np.exp(coefs["Lasso"]) - 1)
effect = effect.reindex(effect.abs().sort_values().index)
fig, ax = plt.subplots(1, 2, figsize=(13, 5))
ax[0].barh(effect.index, effect, color=["tab:blue" if e > 0 else "darkorange" for e in effect])
ax[0].axvline(0, color="black", linewidth=1)
ax[0].set_title("Odds and my usual stake matter most, not my last result")
ax[0].set_xlabel("Change in my stake when the feature goes up by 1 std (%)")
ax[1].scatter(lasso.predict(X_test), residuals, alpha=0.7)
ax[1].axhline(0, color="black", linewidth=1)
ax[1].set_title("Residuals on the newest 36 coupons")
ax[1].set_xlabel("Predicted log stake")
ax[1].set_ylabel("Real minus predicted")
plt.tight_layout()
plt.savefig(reports / "ml_2_regression.png", dpi=300)
