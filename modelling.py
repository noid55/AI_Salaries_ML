# %% [markdown]
# # Salary band classification (DATA3800)
# Predict a salary band (Low / Medium / High) from job and company features.
# Steps: load -> split -> bands -> features -> baseline -> models -> evaluation -> exposure variant.

# %% 1. Imports and settings
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, f1_score, classification_report,
                             ConfusionMatrixDisplay)

RANDOM_STATE = 42  # fixed seed so results repeat
os.makedirs("figures", exist_ok=True)
os.makedirs("results", exist_ok=True)

# %% 2. Load and sanity-check the frozen dataset
df = pd.read_csv("clean_salaries.csv")
print(df.shape)                                   # expect (71913, 22)
print("Share without exposure score:", round(df["exposure_2025"].isna().mean(), 3))  # ~0.24
print(df["experience_level"].unique())            # expect EN, MI, SE, EX only
assert df.shape == (71913, 22)

# %% 3. Split first, then define salary bands from the TRAINING data only
train_df, test_df = train_test_split(df, test_size=0.2, random_state=RANDOM_STATE)

cuts = train_df["salary_in_usd"].quantile([1/3, 2/3]).to_numpy()
LABELS = ["Low", "Medium", "High"]

def to_band(salary):
    return pd.cut(salary, [-np.inf, *cuts, np.inf], labels=LABELS).astype(str)

y_train = to_band(train_df["salary_in_usd"])
y_test = to_band(test_df["salary_in_usd"])

print("Band cut-offs (USD):", cuts.round(0))     # 🎤 goes in presentation-log
print(y_train.value_counts(normalize=True).round(3))   # should be ~0.33 each
print(y_train.value_counts())                      # class sizes

# %% 4. Features (target-derived columns are deliberately NOT included)
cat_cols = ["employment_type", "job_category", "employee_residence",
            "company_location", "company_size"]
num_cols = ["work_year", "remote_ratio", "exposure_2025"]
features = ["experience_level"] + cat_cols + num_cols

FORBIDDEN = {"salary", "salary_in_usd", "salary_currency", "salary_outlier_flag"}
assert FORBIDDEN.isdisjoint(features), "target leakage: remove these columns"

X_train, X_test = train_df[features], test_df[features]

# %% 5. Preprocessing (lives inside the Pipeline, so it is fitted on training data only)
def make_preprocessor(categorical, numeric=num_cols):
    return ColumnTransformer([
        ("exp", Pipeline([
            ("ord", OrdinalEncoder(categories=[["EN", "MI", "SE", "EX"]])),
            ("scale", StandardScaler()),
        ]), ["experience_level"]),
        ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=100), categorical),
        ("num", Pipeline([
            ("impute", SimpleImputer(strategy="median", add_indicator=True)),
            ("scale", StandardScaler()),
        ]), numeric),
    ])

pre = make_preprocessor(cat_cols)
print("Columns after preprocessing:", pre.fit_transform(X_train).shape)

# %% 6. Baseline, logistic regression, random forest
models = {
    "Baseline (most frequent)": DummyClassifier(strategy="most_frequent"),
    "Logistic regression": LogisticRegression(max_iter=1000),
    "Random forest": RandomForestClassifier(
        n_estimators=300, random_state=RANDOM_STATE, n_jobs=-1),
    "Random forest (min_samples_leaf=20)": RandomForestClassifier(
    n_estimators=300, min_samples_leaf=20, random_state=RANDOM_STATE, n_jobs=-1),
}

# 5-fold cross-validation on the TRAINING data only (week 45: choosing between models
# is the validation set's job). Each fold takes a turn as the validation set, so every
# model gets 5 scores. The test set is not touched here.
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

fitted, rows = {}, []
for name, clf in models.items():
    pipe = Pipeline([("pre", make_preprocessor(cat_cols)), ("model", clf)])
    cv_f1 = cross_val_score(pipe, X_train, y_train, cv=cv, scoring="f1_macro")
    pipe.fit(X_train, y_train)
    pred = pipe.predict(X_test)
    fitted[name] = pipe
    rows.append({
        "model": name,
        "CV macro F1 mean": cv_f1.mean(),
        "CV macro F1 std": cv_f1.std(),
        # Week 44: overfitting = training score much higher than test score
        "train accuracy": accuracy_score(y_train, pipe.predict(X_train)),
        "test accuracy": accuracy_score(y_test, pred),
        "test macro F1": f1_score(y_test, pred, average="macro"),
    })

comparison = pd.DataFrame(rows).round(3)
comparison["train-test gap"] = (comparison["train accuracy"] - comparison["test accuracy"]).round(3)
print(comparison)                                   # required: model comparison table
comparison.to_csv("results/model_comparison.csv", index=False)



# %% 7. Evaluate the best model: report + confusion matrix
# Final model: the tuned forest. CV slightly prefers logistic regression (0.514 vs 0.505),
# but the forest gives the required feature importance and the agent uses it (decisions.md §7).
best = fitted["Random forest (min_samples_leaf=20)"]
best_pred = best.predict(X_test)
print(classification_report(y_test, best_pred, labels=LABELS))

ConfusionMatrixDisplay.from_predictions(y_test, best_pred, labels=LABELS)
plt.title("Confusion matrix: tuned random forest (test set)")
plt.savefig("figures/confusion_matrix.png", dpi=200, bbox_inches="tight")
plt.close()

ConfusionMatrixDisplay.from_predictions(y_test, best_pred, labels=LABELS,
                                        normalize="true", values_format=".0%")
plt.title("Confusion matrix, row percentages: tuned random forest")
plt.savefig("figures/confusion_matrix_normalized.png", dpi=200, bbox_inches="tight")
plt.close()

# %% 8. Feature importance (random forest)
def plot_importance(pipe, title, path, top=15):
    names = pipe["pre"].get_feature_names_out()
    imp = pd.Series(pipe["model"].feature_importances_, index=names)
    imp = imp.sort_values(ascending=False).head(top)
    ax = imp.plot.barh(figsize=(8, 6))
    ax.invert_yaxis()
    ax.set_xlabel("Importance (mean decrease in impurity)")
    ax.set_title(title)
    plt.savefig(path, dpi=200, bbox_inches="tight")
    plt.close()
    return imp

imp_full = plot_importance(best, "Feature importance (tuned forest): all features",
                           "figures/feature_importance_full.png")

# %% 9. Ablation: what do job category and AI exposure add?
# NOTE: the ablation uses a forest with default settings (no min_samples_leaf),
# so its "Full model" row (0.511) differs from the tuned forest in cell 6 (0.516).
def run_variant(name, drop):
    cats = [c for c in cat_cols if c not in drop]
    nums = [c for c in num_cols if c not in drop]
    cols = ["experience_level"] + cats + nums
    pipe = Pipeline([
        ("pre", make_preprocessor(cats, nums)),
        ("model", RandomForestClassifier(n_estimators=300, random_state=RANDOM_STATE, n_jobs=-1)),
    ])
    pipe.fit(train_df[cols], y_train)
    pred = pipe.predict(test_df[cols])
    return {"model": name,
            "accuracy": accuracy_score(y_test, pred),
            "macro F1": f1_score(y_test, pred, average="macro")}

ablation = pd.DataFrame([
    run_variant("Full model", drop=[]),
    run_variant("Without exposure_2025", drop=["exposure_2025"]),
    run_variant("Without job_category", drop=["job_category"]),
    run_variant("Without both", drop=["job_category", "exposure_2025"]),
]).round(3)
print(ablation)
ablation.to_csv("results/ablation.csv", index=False)


# %% 10. Median salary by AI exposure value (descriptive, not a model)
exp_table = (df.dropna(subset=["exposure_2025"])
               .groupby("exposure_2025")["salary_in_usd"]
               .agg(["count", "median"]).round(0))
print(exp_table)
exp_table.to_csv("results/exposure_vs_salary.csv")

# %% 11. Feature importance without job_category (same tuned forest as the main model)
cols_nc = [c for c in features if c != "job_category"]
cats_nc = [c for c in cat_cols if c != "job_category"]
no_cat_tuned = Pipeline([
    ("pre", make_preprocessor(cats_nc, num_cols)),
    ("model", RandomForestClassifier(n_estimators=300, min_samples_leaf=20,
                                     random_state=RANDOM_STATE, n_jobs=-1)),
])
no_cat_tuned.fit(train_df[cols_nc], y_train)
plot_importance(no_cat_tuned,
                "Feature importance (tuned forest): without job_category",
                "figures/feature_importance_no_category.png")

# %% 12. Save the trained model for the agent
import joblib
joblib.dump({"model": best, "features": features, "cuts": cuts, "labels": LABELS},
            "results/salary_band_model.joblib", compress=3)