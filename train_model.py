import os
from urllib.parse import urlparse

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GroupShuffleSplit, StratifiedGroupKFold

from utils.feature_extractor import extract_features


def _extract_group_domain(url):
    """
    Extract registered-domain-like group key (strip port and leading 'www.',
    keep last two labels) to prevent same-domain leakage across train/test splits.
    """

    host = urlparse(url).netloc.lower().split("@")[-1].split(":")[0]
    if host.startswith("www."):
        host = host[4:]
    parts = host.split(".")
    if len(parts) >= 2:
        return ".".join(parts[-2:])
    return host


def main():
    dataset_path = "dataset/PhiUSIIL_Phishing_URL_Dataset.csv"

    print("Loading dataset...")
    df = pd.read_csv(dataset_path, usecols=["URL", "label"])
    initial_rows = len(df)

    df = df.dropna(subset=["URL", "label"])
    df["URL"] = df["URL"].astype(str).str.strip()
    df = df[df["URL"] != ""]
    df = df.drop_duplicates(subset=["URL"]).reset_index(drop=True)

    print(f"Initial rows: {initial_rows}")
    print(f"Cleaned & deduplicated rows: {len(df)}")
    print("Label distribution:", df["label"].value_counts().to_dict())

    print("Extracting URL features...")
    feature_rows = [extract_features(url) for url in df["URL"]]
    X = pd.DataFrame(feature_rows)
    y = df["label"].astype(int)
    groups = df["URL"].apply(_extract_group_domain)

    print(f"Feature count: {X.shape[1]}")
    print("Feature names:", X.columns.tolist())
    print(f"Unique domain groups: {groups.nunique()}")

    # Domain-grouped 80/20 split to prevent same-domain leakage
    gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
    train_idx, test_idx = next(gss.split(X, y, groups))

    X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
    y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]
    groups_train = groups.iloc[train_idx]

    print(f"Train size: {len(X_train)} | Test size: {len(X_test)}")
    print(
        f"Domain overlap between train and test: "
        f"{len(set(groups.iloc[train_idx]) & set(groups.iloc[test_idx]))}"
    )

    # Hyperparameter tuning using 3-fold StratifiedGroupKFold
    print("\nTuning Random Forest hyperparameters (StratifiedGroupKFold)...")
    cv = StratifiedGroupKFold(n_splits=3)
    param_grid = [
        {"n_estimators": 150, "max_depth": 15, "min_samples_leaf": 2, "max_features": "sqrt"},
        {"n_estimators": 200, "max_depth": 20, "min_samples_leaf": 2, "max_features": "sqrt"},
        {"n_estimators": 200, "max_depth": None, "min_samples_leaf": 2, "max_features": "sqrt"},
        {"n_estimators": 200, "max_depth": 20, "min_samples_leaf": 5, "max_features": "sqrt"},
    ]

    best_params = None
    best_cv_f1 = -1.0

    for params in param_grid:
        fold_f1s = []
        for tr_i, val_i in cv.split(X_train, y_train, groups_train):
            clf = RandomForestClassifier(
                **params,
                min_samples_split=5,
                class_weight="balanced",
                random_state=42,
                n_jobs=-1,
            )
            clf.fit(X_train.iloc[tr_i], y_train.iloc[tr_i])
            val_pred = clf.predict(X_train.iloc[val_i])
            fold_f1s.append(f1_score(y_train.iloc[val_i], val_pred, average="macro"))
        mean_f1 = sum(fold_f1s) / len(fold_f1s)
        print(f"Params {params} -> CV Macro-F1: {mean_f1:.4f}")
        if mean_f1 > best_cv_f1:
            best_cv_f1 = mean_f1
            best_params = params

    print(f"\nBest Params: {best_params} (CV Macro-F1: {best_cv_f1:.4f})")

    # Train final model on full domain-grouped training split
    model = RandomForestClassifier(
        **best_params,
        min_samples_split=5,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)

    # Evaluate on domain-disjoint hold-out test set
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]

    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, pos_label=1)
    rec = recall_score(y_test, y_pred, pos_label=1)
    f1 = f1_score(y_test, y_pred, pos_label=1)
    macro_f1 = f1_score(y_test, y_pred, average="macro")
    roc_auc = roc_auc_score(y_test, y_proba)
    pr_auc = average_precision_score(y_test, y_proba)
    cm = confusion_matrix(y_test, y_pred)

    print("\n=== Domain-Disjoint Hold-Out Test Metrics ===")
    print(f"Accuracy:  {acc * 100:.2f}%")
    print(f"Precision (Legit=1): {prec:.4f}")
    print(f"Recall    (Legit=1): {rec:.4f}")
    print(f"F1-score  (Legit=1): {f1:.4f}")
    print(f"Macro F1-score:      {macro_f1:.4f}")
    print(f"ROC-AUC:             {roc_auc:.4f}")
    print(f"PR-AUC:              {pr_auc:.4f}")
    print("\nClassification Report:\n", classification_report(y_test, y_pred, digits=4))
    print("Confusion Matrix (rows=true [0=Phish, 1=Legit], cols=pred):\n", cm)

    # Save retrained model
    os.makedirs("model", exist_ok=True)
    joblib.dump(model, "model/phishing_model.pkl")
    print("\nModel saved successfully to model/phishing_model.pkl")


if __name__ == "__main__":
    main()
