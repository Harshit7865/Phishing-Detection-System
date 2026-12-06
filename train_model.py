"""
train_model.py
--------------
Poora ML workflow ek script me:
  1 load -> 2 explore -> 3 clean -> 4 features -> 5 X/y -> 6 split
  7 train -> 8 predict -> 9 evaluate -> 10 save

Run:  python train_model.py
"""
import json
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")  # window kholne ki jagah seedha image file save karo
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from feature_extraction import FEATURE_LABELS, FEATURE_NAMES, extract_features_df

RANDOM_STATE = 42
DATASET_PATH = Path("dataset.csv")
MODEL_PATH = Path("model.pkl")
METRICS_PATH = Path("metrics.json")
ASSETS = Path("assets")
ASSETS.mkdir(exist_ok=True)

GREEN, LIGHT_GREEN, RED = "#1B8A4B", "#8FD0A5", "#C0392B"


def scores(y_true, y_pred):
    """Phishing (1) ko 'positive class' maan kar metrics nikalo."""
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred, zero_division=0),
        "f1": f1_score(y_true, y_pred, zero_division=0),
        "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp),
    }


def main():
    # 1) LOAD
    if not DATASET_PATH.exists():
        raise SystemExit("dataset.csv not found. Run: python prepare_dataset.py")
    df = pd.read_csv(DATASET_PATH)
    print(f"Loaded {len(df):,} rows")

    # 2) EXPLORE + 3) CLEAN
    rows_raw = len(df)
    df = df.dropna(subset=["url", "is_phishing"])
    df["url"] = df["url"].astype(str).str.strip()
    df = df[df["url"] != ""]
    df = df.drop_duplicates(subset="url")  # same URL train aur test dono me na aaye (leakage)
    df = df.drop_duplicates(subset="url", keep="first")
    df["is_phishing"] = df["is_phishing"].astype(int)
    print(f"After cleaning: {len(df):,} rows (removed {rows_raw - len(df):,})")

    counts = df["is_phishing"].value_counts()
    n_legit, n_phish = int(counts.get(0, 0)), int(counts.get(1, 0))
    print(f"Legitimate: {n_legit:,} | Phishing: {n_phish:,} | "
          f"Phishing share: {n_phish / len(df):.1%}")

    # 4) FEATURES  5) X and y
    print("Extracting features (1-2 minutes for large data)...")
    X = extract_features_df(df["url"])
    y = df["is_phishing"].reset_index(drop=True)

    # 6) SPLIT: pehle test set alag (80/20), stratify = dono classes ka ratio same
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y)
    # Train ke andar se validation set: model choose karne ke liye (test ko haath nahi lagate)
    X_tr, X_val, y_tr, y_val = train_test_split(
        X_train, y_train, test_size=0.2, random_state=RANDOM_STATE, stratify=y_train)

    # 7) TRAIN: do models
    def build_models():
        return {
            "Logistic Regression": make_pipeline(
                StandardScaler(),
                LogisticRegression(max_iter=1000, class_weight="balanced",
                                   random_state=RANDOM_STATE)),
            "Random Forest": RandomForestClassifier(
                n_estimators=150, max_depth=20, min_samples_leaf=2,
                class_weight="balanced", n_jobs=-1, random_state=RANDOM_STATE),
        }

    # Model selection: validation set par F1 compare
    val_f1 = {}
    for name, model in build_models().items():
        model.fit(X_tr, y_tr)
        val_f1[name] = f1_score(y_val, model.predict(X_val))
        print(f"[validation] {name}: F1 = {val_f1[name]:.4f}")
    best_name = max(val_f1, key=val_f1.get)

    # Ab dono ko poore train set par train karo aur test set par ek baar evaluate karo
    results, fitted = {}, {}
    for name, model in build_models().items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)  # 8) PREDICT
        results[name] = scores(y_test, y_pred)  # 9) EVALUATE
        fitted[name] = model
        r = results[name]
        print(f"[test] {name}: acc={r['accuracy']:.4f} prec={r['precision']:.4f} "
              f"recall={r['recall']:.4f} f1={r['f1']:.4f}")
    print(f"Chosen model (best validation F1): {best_name}")

    # 10) SAVE
    joblib.dump(fitted[best_name], MODEL_PATH)

    # Charts
    sns.set_theme(style="whitegrid")
    plt.figure(figsize=(4.5, 3.5))
    plt.bar(["Legitimate", "Phishing"], [n_legit, n_phish], color=[GREEN, RED])
    plt.title("Class distribution")
    plt.ylabel("Number of URLs")
    plt.tight_layout()
    plt.savefig(ASSETS / "class_distribution.png", dpi=150)
    plt.close()

    r = results[best_name]
    cm = np.array([[r["tn"], r["fp"]], [r["fn"], r["tp"]]])
    plt.figure(figsize=(4.5, 3.8))
    sns.heatmap(cm, annot=True, fmt=",d", cmap=sns.light_palette(GREEN, as_cmap=True),
                xticklabels=["Legit", "Phishing"], yticklabels=["Legit", "Phishing"],
                cbar=False)
    plt.xlabel("Predicted")
    plt.ylabel("Actual")
    plt.title(f"Confusion matrix ({best_name})")
    plt.tight_layout()
    plt.savefig(ASSETS / "confusion_matrix.png", dpi=150)
    plt.close()

    importances = None
    if "Random Forest" in fitted:
        importances = dict(zip(FEATURE_NAMES, fitted["Random Forest"].feature_importances_))
        order = sorted(importances, key=importances.get)
        plt.figure(figsize=(6, 4.5))
        plt.barh([FEATURE_LABELS[k] for k in order], [importances[k] for k in order], color=GREEN)
        plt.title("Feature importance (Random Forest)")
        plt.tight_layout()
        plt.savefig(ASSETS / "feature_importance.png", dpi=150)
        plt.close()

    metrics = {
        "chosen_model": best_name,
        "validation_f1": val_f1,
        "test_results": results,
        "dataset": {
            "name": "PhiUSIIL Phishing URL Dataset (UCI)",
            "rows_after_cleaning": int(len(df)),
            "rows_removed": int(rows_raw - len(df)),
            "legitimate": n_legit,
            "phishing": n_phish,
            "train_rows": int(len(X_train)),
            "test_rows": int(len(X_test)),
        },
        "feature_importance": importances,
        "features": FEATURE_NAMES,
    }
    METRICS_PATH.write_text(json.dumps(metrics, indent=2))
    print(f"Saved {MODEL_PATH}, {METRICS_PATH} and charts in assets/")


if __name__ == "__main__":
    main()
