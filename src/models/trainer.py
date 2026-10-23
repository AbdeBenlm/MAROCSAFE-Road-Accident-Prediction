"""
ML Model Trainer - Moroccan Road Accident Prevention System
============================================================
Trains and compares multiple models for accident severity prediction,
hotspot clustering, and time-series forecasting.

Models:
  Severity   -> Random Forest, XGBoost, Logistic Regression
  Hotspot    -> DBSCAN, KMeans, Gradient Boosting Regressor
  TimeSeries -> LSTM (Keras), ARIMA (statsmodels)
"""

import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, GradientBoostingRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.cluster import DBSCAN, KMeans
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, confusion_matrix, classification_report,
                             roc_auc_score)
from sklearn.preprocessing import label_binarize

warnings.filterwarnings("ignore")

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
import config

try:
    from xgboost import XGBClassifier
    HAS_XGB = True
except ImportError:
    HAS_XGB = False
    print("[Trainer] XGBoost not installed, will skip XGB model")


# ================================================================
# 1. SEVERITY CLASSIFICATION MODELS
# ================================================================

def train_severity_models(X: pd.DataFrame, y: pd.Series) -> dict:
    """
    Train 3 classification models for accident severity prediction.
    Returns dict of {model_name: {model, metrics, predictions}}.
    """
    cfg = config.MODEL_CONFIG
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=cfg["test_size"], random_state=cfg["random_state"],
        stratify=y
    )

    print(f"\n{'=' * 60}")
    print(f"  TRAINING SEVERITY CLASSIFICATION MODELS")
    print(f"  Train: {len(X_train):,}  |  Test: {len(X_test):,}")
    print(f"{'=' * 60}")

    models = {}

    # ── 1a. Random Forest (Main Model) ──
    print("\n[1/3] Training Random Forest Classifier...")
    rf = RandomForestClassifier(
        n_estimators=cfg["rf_n_estimators"],
        class_weight="balanced",
        random_state=cfg["random_state"],
        n_jobs=-1,
        max_depth=15,
        min_samples_split=5,
    )
    rf.fit(X_train, y_train)
    rf_pred = rf.predict(X_test)
    rf_metrics = _compute_metrics(y_test, rf_pred, rf, X_test, "Random Forest")
    rf_cv = cross_val_score(rf, X, y, cv=cfg["cv_folds"], scoring="f1_weighted", n_jobs=-1)
    rf_metrics["cv_f1_mean"] = round(rf_cv.mean(), 4)
    rf_metrics["cv_f1_std"] = round(rf_cv.std(), 4)
    rf_metrics["feature_importance"] = dict(zip(
        X.columns, rf.feature_importances_.round(4)
    ))
    models["random_forest"] = {"model": rf, "metrics": rf_metrics, "predictions": rf_pred}

    # ── 1b. XGBoost (Challenger) ──
    if HAS_XGB:
        print("\n[2/3] Training XGBoost Classifier...")
        y_train_xgb = y_train - 1
        y_test_xgb = y_test - 1
        xgb = XGBClassifier(
            n_estimators=cfg["xgb_n_estimators"],
            max_depth=cfg["xgb_max_depth"],
            learning_rate=cfg["xgb_learning_rate"],
            random_state=cfg["random_state"],
            n_jobs=-1,
            eval_metric="mlogloss",
            use_label_encoder=False,
        )
        xgb.fit(X_train, y_train_xgb)
        xgb_pred = xgb.predict(X_test) + 1
        xgb_metrics = _compute_metrics(y_test, xgb_pred, xgb, X_test, "XGBoost")
        y_xgb = y - 1
        xgb_cv = cross_val_score(xgb, X, y_xgb, cv=cfg["cv_folds"], scoring="f1_weighted", n_jobs=-1)
        xgb_metrics["cv_f1_mean"] = round(xgb_cv.mean(), 4)
        xgb_metrics["cv_f1_std"] = round(xgb_cv.std(), 4)
        models["xgboost"] = {"model": xgb, "metrics": xgb_metrics, "predictions": xgb_pred}
    else:
        print("\n[2/3] Skipping XGBoost (not installed)")

    # ── 1c. Logistic Regression (Baseline) ──
    print("\n[3/3] Training Logistic Regression (baseline)...")
    lr = LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        random_state=cfg["random_state"],
        solver="lbfgs",
        n_jobs=-1,
    )
    lr.fit(X_train, y_train)
    lr_pred = lr.predict(X_test)
    lr_metrics = _compute_metrics(y_test, lr_pred, lr, X_test, "Logistic Regression")
    lr_cv = cross_val_score(lr, X, y, cv=cfg["cv_folds"], scoring="f1_weighted", n_jobs=-1)
    lr_metrics["cv_f1_mean"] = round(lr_cv.mean(), 4)
    lr_metrics["cv_f1_std"] = round(lr_cv.std(), 4)
    models["logistic_regression"] = {"model": lr, "metrics": lr_metrics, "predictions": lr_pred}

    # Store test data for evaluation
    models["_test_data"] = {"X_test": X_test, "y_test": y_test,
                            "X_train": X_train, "y_train": y_train}

    return models


def _compute_metrics(y_true, y_pred, model, X_test, name: str) -> dict:
    """Compute all evaluation metrics for a classifier."""
    acc = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred, average="weighted", zero_division=0)
    rec = recall_score(y_true, y_pred, average="weighted", zero_division=0)
    f1 = f1_score(y_true, y_pred, average="weighted", zero_division=0)
    cm = confusion_matrix(y_true, y_pred)

    # ROC-AUC (one-vs-rest for multiclass)
    try:
        classes = sorted(y_true.unique())
        y_bin = label_binarize(y_true, classes=classes)
        if hasattr(model, "predict_proba"):
            y_prob = model.predict_proba(X_test)
            roc = roc_auc_score(y_bin, y_prob, multi_class="ovr", average="weighted")
        else:
            roc = None
    except Exception:
        roc = None

    metrics = {
        "accuracy": round(acc, 4),
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1_score": round(f1, 4),
        "roc_auc": round(roc, 4) if roc else None,
        "confusion_matrix": cm.tolist(),
        "classification_report": classification_report(y_true, y_pred, zero_division=0),
    }

    print(f"\n  ── {name} Results ──")
    print(f"  Accuracy:  {acc:.4f}")
    print(f"  Precision: {prec:.4f}")
    print(f"  Recall:    {rec:.4f}")
    print(f"  F1-Score:  {f1:.4f}")
    if roc:
        print(f"  ROC-AUC:   {roc:.4f}")

    return metrics


# ================================================================
# 2. HOTSPOT CLUSTERING MODELS
# ================================================================

def train_hotspot_models(df: pd.DataFrame) -> dict:
    """
    Train DBSCAN and KMeans clustering on geographic coordinates
    to identify accident hotspots.
    """
    cfg = config.MODEL_CONFIG
    coords = df[["latitude", "longitude"]].values

    print(f"\n{'=' * 60}")
    print(f"  TRAINING HOTSPOT CLUSTERING MODELS")
    print(f"{'=' * 60}")

    models = {}

    # ── DBSCAN - density-based natural clusters ──
    print("\n[1/3] Training DBSCAN Clustering...")
    dbscan = DBSCAN(
        eps=cfg["dbscan_eps"],
        min_samples=cfg["dbscan_min_samples"],
        metric="haversine",
        n_jobs=-1,
    )
    # Convert to radians for haversine
    coords_rad = np.radians(coords)
    db_labels = dbscan.fit_predict(coords_rad)
    n_clusters = len(set(db_labels)) - (1 if -1 in db_labels else 0)
    n_noise = (db_labels == -1).sum()
    print(f"  DBSCAN found {n_clusters} clusters, {n_noise} noise points")
    models["dbscan"] = {"model": dbscan, "labels": db_labels,
                         "n_clusters": n_clusters, "n_noise": n_noise}

    # ── KMeans - fixed k zones ──
    print("\n[2/3] Training KMeans Clustering...")
    kmeans = KMeans(
        n_clusters=cfg["kmeans_n_clusters"],
        random_state=cfg["random_state"],
        n_init=10,
    )
    km_labels = kmeans.fit_predict(coords)
    print(f"  KMeans created {cfg['kmeans_n_clusters']} zone clusters")
    models["kmeans"] = {"model": kmeans, "labels": km_labels,
                         "centers": kmeans.cluster_centers_.tolist()}

    # ── Gradient Boosting Regressor - risk score per zone ──
    print("\n[3/3] Training Gradient Boosting Risk Scorer...")
    # Create zone-level features from KMeans
    df_zones = df.copy()
    df_zones["zone"] = km_labels
    zone_features = df_zones.groupby("zone").agg({
        "severity": "mean",
        "num_dead": "sum",
        "num_injured": "sum",
        "accident_id": "count",
        "latitude": "mean",
        "longitude": "mean",
    }).rename(columns={"accident_id": "accident_count", "severity": "avg_severity"})

    zone_features["risk_score"] = (
        0.4 * (zone_features["avg_severity"] / 3) +
        0.3 * (zone_features["accident_count"] / zone_features["accident_count"].max()) +
        0.3 * (zone_features["num_dead"] / (zone_features["num_dead"].max() + 1))
    ).round(3)

    if len(zone_features) > 3:
        X_zone = zone_features[["latitude", "longitude", "accident_count", "avg_severity"]].values
        y_zone = zone_features["risk_score"].values
        gbr = GradientBoostingRegressor(
            n_estimators=100, random_state=cfg["random_state"],
            max_depth=4, learning_rate=0.1
        )
        gbr.fit(X_zone, y_zone)
        models["gradient_boosting_risk"] = {"model": gbr, "zone_features": zone_features}
        print(f"  GBR trained on {len(zone_features)} zones")
    else:
        print("  Insufficient zones for GBR training")

    return models


# ================================================================
# 3. TIME-SERIES MODELS
# ================================================================

def train_time_series_models(df: pd.DataFrame) -> dict:
    """
    Train ARIMA and (optionally) LSTM for daily accident count forecasting.
    """
    print(f"\n{'=' * 60}")
    print(f"  TRAINING TIME-SERIES MODELS")
    print(f"{'=' * 60}")

    models = {}

    # Prepare daily accident counts
    daily = df.groupby(df["date"].dt.date).size().reset_index(name="count")
    daily.columns = ["date", "count"]
    daily["date"] = pd.to_datetime(daily["date"])
    daily = daily.set_index("date").asfreq("D", fill_value=0)

    # ── ARIMA ──
    print("\n[1/2] Training ARIMA model...")
    try:
        from statsmodels.tsa.arima.model import ARIMA
        # Use last 30 days as test
        train_ts = daily["count"][:-30]
        test_ts = daily["count"][-30:]

        arima = ARIMA(train_ts, order=(2, 1, 2))
        arima_fit = arima.fit()
        arima_forecast = arima_fit.forecast(steps=30)
        arima_rmse = np.sqrt(np.mean((test_ts.values - arima_forecast.values) ** 2))
        print(f"  ARIMA RMSE (30-day forecast): {arima_rmse:.2f}")
        models["arima"] = {
            "model": arima_fit,
            "rmse": arima_rmse,
            "forecast": arima_forecast.values.tolist(),
            "actual": test_ts.values.tolist(),
        }
    except Exception as e:
        print(f"  ARIMA failed: {e}")

    # ── LSTM ──
    print("\n[2/2] Training LSTM model...")
    try:
        import tensorflow as tf
        from tensorflow.keras.models import Sequential
        from tensorflow.keras.layers import LSTM, Dense, Dropout
        from tensorflow.keras.callbacks import EarlyStopping

        # Prepare sequences
        values = daily["count"].values.astype("float32")
        # Normalise
        from sklearn.preprocessing import MinMaxScaler
        scaler = MinMaxScaler()
        values_scaled = scaler.fit_transform(values.reshape(-1, 1)).flatten()

        # Create sliding window sequences
        window = 14
        X_seq, y_seq = [], []
        for i in range(window, len(values_scaled)):
            X_seq.append(values_scaled[i - window:i])
            y_seq.append(values_scaled[i])

        X_seq = np.array(X_seq).reshape(-1, window, 1)
        y_seq = np.array(y_seq)

        split = int(0.8 * len(X_seq))
        X_tr, X_te = X_seq[:split], X_seq[split:]
        y_tr, y_te = y_seq[:split], y_seq[split:]

        model = Sequential([
            LSTM(64, return_sequences=True, input_shape=(window, 1)),
            Dropout(0.2),
            LSTM(32),
            Dropout(0.2),
            Dense(1),
        ])
        model.compile(optimizer="adam", loss="mse")

        es = EarlyStopping(patience=5, restore_best_weights=True)
        history = model.fit(
            X_tr, y_tr, epochs=config.MODEL_CONFIG["lstm_epochs"],
            batch_size=config.MODEL_CONFIG["lstm_batch_size"],
            validation_data=(X_te, y_te), callbacks=[es], verbose=0,
        )

        lstm_pred = model.predict(X_te, verbose=0).flatten()
        lstm_pred_inv = scaler.inverse_transform(lstm_pred.reshape(-1, 1)).flatten()
        y_te_inv = scaler.inverse_transform(y_te.reshape(-1, 1)).flatten()
        lstm_rmse = np.sqrt(np.mean((y_te_inv - lstm_pred_inv) ** 2))
        print(f"  LSTM RMSE: {lstm_rmse:.2f}")

        models["lstm"] = {
            "model": model,
            "scaler": scaler,
            "rmse": lstm_rmse,
            "history": {k: [float(v) for v in vals] for k, vals in history.history.items()},
        }
    except ImportError:
        print("  TensorFlow not installed, skipping LSTM")
    except Exception as e:
        print(f"  LSTM failed: {e}")

    return models


# ================================================================
# SAVE MODELS
# ================================================================

def save_models(severity_models: dict, hotspot_models: dict, ts_models: dict):
    """Persist all trained models to disk using joblib."""
    out = config.MODELS_DIR
    out.mkdir(parents=True, exist_ok=True)

    # Severity classifiers
    for name in ["random_forest", "xgboost", "logistic_regression"]:
        if name in severity_models:
            path = out / f"severity_{name}.pkl"
            joblib.dump(severity_models[name]["model"], path)
            print(f"[Trainer] Saved {name} -> {path}")

    # Hotspot models
    for name in ["dbscan", "kmeans", "gradient_boosting_risk"]:
        if name in hotspot_models:
            path = out / f"hotspot_{name}.pkl"
            joblib.dump(hotspot_models[name]["model"], path)
            print(f"[Trainer] Saved {name} -> {path}")

    # Metrics summary
    metrics = {}
    for name, data in severity_models.items():
        if name.startswith("_"):
            continue
        metrics[name] = data["metrics"]
    joblib.dump(metrics, out / "severity_metrics.pkl")

    # LSTM is saved separately via Keras
    if "lstm" in ts_models and ts_models["lstm"].get("model"):
        lstm_path = out / "timeseries_lstm.keras"
        ts_models["lstm"]["model"].save(str(lstm_path))
        print(f"[Trainer] Saved LSTM -> {lstm_path}")

    # ARIMA
    if "arima" in ts_models:
        joblib.dump(ts_models["arima"]["model"], out / "timeseries_arima.pkl")
        print(f"[Trainer] Saved ARIMA -> {out / 'timeseries_arima.pkl'}")

    print(f"\n[Trainer] All models saved to {out}")


# ================================================================
# CLI ENTRY POINT
# ================================================================

if __name__ == "__main__":
    from src.data.processor import process_dataset, prepare_ml_features, apply_smote

    # Load processed data
    filepath = config.PROCESSED_DATA_DIR / "accidents_morocco_cleaned.csv"
    df = pd.read_csv(filepath, parse_dates=["date"])
    df = process_dataset(df)

    # Severity models
    X, y, feature_names = prepare_ml_features(df)
    X_res, y_res = apply_smote(X, y)
    severity_models = train_severity_models(X_res, y_res)

    # Hotspot models
    hotspot_models = train_hotspot_models(df)

    # Time-series models
    ts_models = train_time_series_models(df)

    # Save
    save_models(severity_models, hotspot_models, ts_models)
