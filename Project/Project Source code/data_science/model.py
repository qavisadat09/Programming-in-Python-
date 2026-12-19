"""Step 7: analytical modelling with scikit-learn.

1. Pre-screening classifier (supervised): can we tell whether a donor will pass screening
   from what a volunteer knows before any blood test (age, gender, weight, medical condition,
   donation history)? A multiple linear regression is the reference model; logistic regression
   and a random forest are compared against it and against a do-nothing baseline.
2. Min-Max vs standard scaling comparison (fitted on the training set only).

rule_tree() and donor_segments() are kept in this file but are not run by run_models(),
so they do not appear in the app, the charts or the saved outputs.
"""

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score, precision_score, r2_score,
                             recall_score, roc_auc_score, silhouette_score)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MinMaxScaler, OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier, export_text

from data_science.settings import RANDOM_STATE, TEST_SIZE

PRESCREEN_NUMERIC = ["age", "weight_kg", "total_donations", "years_registered"]
PRESCREEN_CATEGORICAL = ["gender", "medical_condition", "blood_group", "region"]
TARGET = "health_eligible"
REFERENCE = "Multiple linear regression (reference)"
BASELINE = "Baseline (always 'eligible')"


class LinearRegressionClassifier(ClassifierMixin, BaseEstimator):
    """Multiple linear regression used as a classifier (a "linear probability model").

    It fits y = b0 + b1*x1 + ... + bn*xn on the 0/1 target with ordinary least squares.
    The prediction is read as a probability (clipped to 0-1) and a donor is classed as
    eligible when it is at least `threshold`.
    """

    def __init__(self, threshold=0.5):
        self.threshold = threshold

    def fit(self, X, y):
        self.regression_ = LinearRegression().fit(X, y)
        self.classes_ = np.array([0, 1])
        return self

    def predict_proba(self, X):
        p = np.clip(self.regression_.predict(X), 0, 1)
        return np.column_stack([1 - p, p])

    def predict(self, X):
        return (self.predict_proba(X)[:, 1] >= self.threshold).astype(int)


def _preprocessor(numeric, categorical):
    # Lab 9
    return ColumnTransformer([
        ("numbers", StandardScaler(), numeric),
        ("categories", OneHotEncoder(handle_unknown="ignore"), categorical),
    ])


def _scores(y_true, y_pred, y_prob):
    return {
        "accuracy": round(accuracy_score(y_true, y_pred), 4),
        "precision": round(precision_score(y_true, y_pred, zero_division=0), 4),
        "recall": round(recall_score(y_true, y_pred, zero_division=0), 4),
        "f1": round(f1_score(y_true, y_pred, zero_division=0), 4),
        "roc_auc": round(roc_auc_score(y_true, y_prob), 4) if y_prob is not None else None,
    }


def prescreen_models(df):
    """Train and compare classifiers that predict screening success without a blood test."""
    features = PRESCREEN_NUMERIC + PRESCREEN_CATEGORICAL
    # Lab 9
    X, y = df[features], df[TARGET].astype(int)
    # Lab 9
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_SIZE, stratify=y, random_state=RANDOM_STATE)

    candidates = {
        BASELINE: DummyClassifier(strategy="most_frequent"),
        REFERENCE: LinearRegressionClassifier(),
        "Logistic regression": LogisticRegression(max_iter=2000, class_weight="balanced"),
        "Random forest": RandomForestClassifier(n_estimators=300, min_samples_leaf=5, class_weight="balanced",
                                                random_state=RANDOM_STATE, n_jobs=-1),
    }
    folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    results, fitted = [], {}
    for name, estimator in candidates.items():
        # Lab 9
        model = Pipeline([("prepare", _preprocessor(PRESCREEN_NUMERIC, PRESCREEN_CATEGORICAL)),
                          ("model", estimator)])
        cv_f1 = cross_val_score(model, X_train, y_train, cv=folds, scoring="f1")
        model.fit(X_train, y_train)
        prob = model.predict_proba(X_test)[:, 1]
        row = {"model": name, "cv_f1_mean": round(cv_f1.mean(), 4), "cv_f1_std": round(cv_f1.std(), 4)}
        row.update(_scores(y_test, model.predict(X_test), prob))
        results.append(row)
        fitted[name] = model

    table = pd.DataFrame(results).set_index("model")
    best_name = table.drop(index=[BASELINE, REFERENCE])["f1"].idxmax()
    reference = _reference_details(fitted[REFERENCE], X_test, y_test)
    best = fitted[best_name]
    y_pred = best.predict(X_test)

    importance = permutation_importance(best, X_test, y_test, scoring="f1", n_repeats=10,
                                        random_state=RANDOM_STATE, n_jobs=-1)
    importances = pd.Series(importance.importances_mean, index=features).sort_values(ascending=False).round(4)

    # Where does the best model go wrong? Mostly donors whose hemoglobin turns out to be low.
    test = df.loc[X_test.index]
    false_pass = test[(y_pred == 1) & (y_test == 0)]
    return {
        "table": table,
        "best_name": best_name,
        "confusion": confusion_matrix(y_test, y_pred).tolist(),
        "importances": importances,
        "test_size": int(len(y_test)),
        "false_pass": int(len(false_pass)),
        "false_pass_low_hb_pct": round(float(false_pass["low_hemoglobin"].mean() * 100), 1) if len(false_pass) else 0.0,
        "false_pass_female_pct": round(float((false_pass["gender"] == "Female").mean() * 100), 1) if len(false_pass) else 0.0,
        "reference": reference,
    }


def _reference_details(pipeline, X_test, y_test):
    """R-squared and the largest coefficients of the multiple linear regression."""
    regression = pipeline.named_steps["model"].regression_
    names = [name.split("__", 1)[1] for name in pipeline.named_steps["prepare"].get_feature_names_out()]
    coefficients = pd.Series(regression.coef_, index=names)
    top = coefficients.reindex(coefficients.abs().sort_values(ascending=False).index)[:8].round(3)
    raw = pipeline.named_steps["model"].regression_.predict(pipeline.named_steps["prepare"].transform(X_test))
    return {"r2": round(float(r2_score(y_test, raw)), 4), "intercept": round(float(regression.intercept_), 3),
            "top_coefficients": top}


def rule_tree(df):
    """A depth-3 tree that also sees hemoglobin: does it rediscover the screening rules?"""
    X = pd.DataFrame({
        "hemoglobin": df["hemoglobin"],
        "weight_kg": df["weight_kg"],
        "age": df["age"],
        "has_condition": df["has_condition"].astype(int),
    })
    y = df[TARGET].astype(int)
    # Lab 9
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_SIZE, stratify=y, random_state=RANDOM_STATE)
    tree = DecisionTreeClassifier(max_depth=3, random_state=RANDOM_STATE).fit(X_train, y_train)
    return {
        "accuracy": round(accuracy_score(y_test, tree.predict(X_test)), 4),
        "rules": export_text(tree, feature_names=list(X.columns), decimals=2),
        "tree": tree,
        "feature_names": list(X.columns),
    }


SEGMENT_FEATURES = ["age", "total_donations", "days_since_last", "years_registered"]


def donor_segments(df, k_range=range(2, 7)):
    """K-Means on donors who have donated at least once; k chosen by silhouette score."""
    donors = df[df["has_donated"]].copy()
    # Lab 9
    X = StandardScaler().fit_transform(donors[SEGMENT_FEATURES])
    sample = np.random.default_rng(RANDOM_STATE).choice(len(X), size=min(4000, len(X)), replace=False)

    silhouettes = {}
    inertias = {}
    for k in k_range:
        km = KMeans(n_clusters=k, n_init=10, random_state=RANDOM_STATE).fit(X)
        silhouettes[k] = round(float(silhouette_score(X[sample], km.labels_[sample])), 4)
        inertias[k] = round(float(km.inertia_), 1)
    # Use 4 segments unless another k is clearly better: 4 groups are easy to act on.
    best_k = max(silhouettes, key=silhouettes.get)
    k = 4 if silhouettes[4] >= silhouettes[best_k] - 0.03 else best_k
    km = KMeans(n_clusters=k, n_init=10, random_state=RANDOM_STATE).fit(X)
    donors["segment"] = km.labels_

    # Lab 7
    profile = donors.groupby("segment").agg(
        donors=("donor_id", "size"), age=("age", "mean"), donations=("total_donations", "mean"),
        days_since=("days_since_last", "mean"), years_registered=("years_registered", "mean"),
        can_donate_pct=("can_donate_now", "mean"))
    profile["can_donate_pct"] = (profile["can_donate_pct"] * 100).round(1)
    profile = profile.round(1)
    profile["name"] = _segment_names(donors)
    donors["segment_name"] = donors["segment"].map(profile["name"])
    return {"k": k, "silhouettes": silhouettes, "inertias": inertias, "profile": profile,
            "labels": donors[["donor_id", "segment", "segment_name"]], "X": X, "segment": km.labels_}


# For each feature: word used when a segment is far above / far below the average donor.
SEGMENT_WORDS = {
    "age": ("older", "younger"),
    "total_donations": ("frequent donors", "few donations"),
    "days_since_last": ("lapsed", "recent"),
    "years_registered": ("long-registered", "newly registered"),
}


def _segment_names(donors):
    """Name each cluster after the two features where it differs most from the average donor."""
    means = donors.groupby("segment")[SEGMENT_FEATURES].mean()
    z = (means - donors[SEGMENT_FEATURES].mean()) / donors[SEGMENT_FEATURES].std()
    names = []
    for segment, row in z.iterrows():
        top = row.abs().sort_values(ascending=False).index[:2]
        words = [SEGMENT_WORDS[f][0] if row[f] > 0 else SEGMENT_WORDS[f][1] for f in top]
        name = f"{words[0].capitalize()}, {words[1]}"
        names.append(name if name not in names else f"{name} ({segment})")
    return names


SCALING_FEATURES = ["age", "weight_kg", "hemoglobin", "total_donations"]


def scaling_comparison(df):
    """Min-Max scaling vs standardization of the numerical features.

    Both scalers are fitted on the training set only and then applied to the test set,
    so no information from the test data leaks into the preprocessing.
    """
    # Lab 9
    train, test = train_test_split(df[SCALING_FEATURES], test_size=TEST_SIZE, random_state=RANDOM_STATE)
    minmax = MinMaxScaler().fit(train)          # X' = (X - min) / (max - min)  -> range 0 to 1
    standard = StandardScaler().fit(train)      # Z = (X - mean) / std          -> mean 0, std 1
    train_mm, test_mm = minmax.transform(train), minmax.transform(test)
    train_std = standard.transform(train)
    rows = []
    for i, feature in enumerate(SCALING_FEATURES):
        rows.append({
            "feature": feature,
            "original_min": round(float(train[feature].min()), 2),
            "original_max": round(float(train[feature].max()), 2),
            "minmax_train_min": round(float(train_mm[:, i].min()), 3),
            "minmax_train_max": round(float(train_mm[:, i].max()), 3),
            "minmax_test_min": round(float(test_mm[:, i].min()), 3),
            "minmax_test_max": round(float(test_mm[:, i].max()), 3),
            "standard_train_mean": round(float(train_std[:, i].mean()), 3),
            "standard_train_std": round(float(train_std[:, i].std()), 3),
        })
    return pd.DataFrame(rows).set_index("feature")


def run_models(df):
    return {"prescreen": prescreen_models(df), "scaling": scaling_comparison(df)}
