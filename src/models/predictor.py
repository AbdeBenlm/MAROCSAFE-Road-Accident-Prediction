"""
Predictor Module - Moroccan Road Accident Prevention System
============================================================
Loads trained models and provides prediction interfaces for:
  - Single accident severity prediction
  - Zone-level risk scoring
  - Time-series accident count forecasting
"""

import sys
from pathlib import Path
from datetime import datetime

import numpy as np
import pandas as pd
import joblib

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
import config


class AccidentPredictor:
    """
    Unified prediction interface for all trained models.
    Loads models from disk and exposes prediction methods.
    """

    def __init__(self):
        self.models = {}
        self.metrics = {}
        self._load_models()

    def _load_models(self):
        """Load all saved models from the models_output directory."""
        model_dir = config.MODELS_DIR

        # Severity classifiers
        for name in ["random_forest", "xgboost", "logistic_regression"]:
            path = model_dir / f"severity_{name}.pkl"
            if path.exists():
                self.models[name] = joblib.load(path)
                print(f"[Predictor] Loaded {name}")

        # Hotspot models
        for name in ["dbscan", "kmeans", "gradient_boosting_risk"]:
            path = model_dir / f"hotspot_{name}.pkl"
            if path.exists():
                self.models[name] = joblib.load(path)
                print(f"[Predictor] Loaded {name}")

        # Metrics
        metrics_path = model_dir / "severity_metrics.pkl"
        if metrics_path.exists():
            self.metrics = joblib.load(metrics_path)

        # ARIMA
        arima_path = model_dir / "timeseries_arima.pkl"
        if arima_path.exists():
            self.models["arima"] = joblib.load(arima_path)
            print("[Predictor] Loaded ARIMA")

        # LSTM
        lstm_path = model_dir / "timeseries_lstm.keras"
        if lstm_path.exists():
            try:
                from tensorflow.keras.models import load_model
                self.models["lstm"] = load_model(str(lstm_path))
                print("[Predictor] Loaded LSTM")
            except ImportError:
                print("[Predictor] TensorFlow not available for LSTM")

        print(f"[Predictor] {len(self.models)} models loaded")

    def predict_severity(self, features: dict, model_name: str = "random_forest") -> dict:
        """
        Predict accident severity from input features.

        Parameters
        ----------
        features : dict
            Keys: hour, month, day_of_week_num, is_weekend, is_rush_hour,
                  is_night, is_holiday, num_vehicles, driver_age, latitude,
                  longitude, temperature, road_risk_score, weather_risk_score,
                  time_risk_score, combined_risk_score, and encoded categoricals.
        model_name : str
            Which model to use (random_forest / xgboost / logistic_regression).

        Returns
        -------
        dict with prediction, confidence, severity_label.
        """
        model = self.models.get(model_name)
        if model is None:
            return {"error": f"Model '{model_name}' not loaded"}

        # Build feature vector in expected order
        feature_cols = [
            "hour", "month", "day_of_week_num", "is_weekend", "is_rush_hour",
            "is_night", "is_holiday", "num_vehicles", "driver_age",
            "road_risk_score", "weather_risk_score", "time_risk_score",
            "combined_risk_score", "region_encoded", "road_type_encoded",
            "weather_condition_encoded", "vehicle_type_encoded",
            "driver_gender_encoded", "season_encoded",
            "latitude", "longitude", "temperature",
        ]

        X = pd.DataFrame([features])
        # Fill missing columns with 0
        for col in feature_cols:
            if col not in X.columns:
                X[col] = 0
        X = X[feature_cols]

        pred = model.predict(X)[0]
        severity_map = {1: "Light", 2: "Serious", 3: "Fatal"}

        result = {
            "prediction": int(pred),
            "severity_label": severity_map.get(pred, "Unknown"),
            "model_used": model_name,
        }

        # Confidence from predict_proba
        if hasattr(model, "predict_proba"):
            proba = model.predict_proba(X)[0]
            result["confidence"] = round(float(max(proba)) * 100, 1)
            result["probabilities"] = {
                severity_map[i + 1]: round(float(p) * 100, 1)
                for i, p in enumerate(proba)
            }

        return result

    def predict_zone_risk(self, lat: float, lng: float) -> dict:
        """
        Predict risk score for a geographic point using KMeans zones
        and Gradient Boosting regressor.
        """
        kmeans = self.models.get("kmeans")
        gbr = self.models.get("gradient_boosting_risk")

        if kmeans is None:
            return {"error": "KMeans model not loaded"}

        zone = int(kmeans.predict([[lat, lng]])[0])
        result = {"zone_id": zone, "latitude": lat, "longitude": lng}

        if gbr is not None:
            # Use zone centroid + approximate features
            risk = gbr.predict([[lat, lng, 100, 1.5]])[0]
            result["risk_score"] = round(float(np.clip(risk, 0, 1)), 3)
            result["risk_level"] = (
                "HIGH" if risk > 0.7 else "MEDIUM" if risk > 0.4 else "LOW"
            )

        return result

    def forecast_accidents(self, days_ahead: int = 7) -> dict:
        """Forecast daily accident counts for the next N days using ARIMA."""
        arima = self.models.get("arima")
        if arima is None:
            return {"error": "ARIMA model not loaded"}

        try:
            forecast = arima.forecast(steps=days_ahead)
            dates = pd.date_range(
                start=datetime.now().date(), periods=days_ahead, freq="D"
            )
            return {
                "forecast": [
                    {"date": d.strftime("%Y-%m-%d"), "predicted_count": max(0, round(float(v)))}
                    for d, v in zip(dates, forecast)
                ],
                "model": "ARIMA(2,1,2)",
            }
        except Exception as e:
            return {"error": str(e)}

    def get_model_comparison(self) -> dict:
        """Return metrics comparison for all severity models."""
        comparison = {}
        for name, metrics in self.metrics.items():
            comparison[name] = {
                "accuracy": metrics.get("accuracy"),
                "precision": metrics.get("precision"),
                "recall": metrics.get("recall"),
                "f1_score": metrics.get("f1_score"),
                "roc_auc": metrics.get("roc_auc"),
                "cv_f1_mean": metrics.get("cv_f1_mean"),
            }
        return comparison


# ================================================================
# CLI ENTRY POINT
# ================================================================

if __name__ == "__main__":
    predictor = AccidentPredictor()

    # Example severity prediction
    sample = {
        "hour": 18, "month": 7, "day_of_week_num": 4,
        "is_weekend": 1, "is_rush_hour": 1, "is_night": 0,
        "is_holiday": 0, "num_vehicles": 2, "driver_age": 25,
        "road_risk_score": 0.7, "weather_risk_score": 0.3,
        "time_risk_score": 0.6, "combined_risk_score": 0.5,
        "latitude": 33.57, "longitude": -7.59, "temperature": 32.0,
    }
    result = predictor.predict_severity(sample)
    print(f"\nSeverity prediction: {result}")

    # Example zone risk
    zone = predictor.predict_zone_risk(33.57, -7.59)
    print(f"Zone risk: {zone}")

    # Model comparison
    print(f"\nModel comparison:\n{predictor.get_model_comparison()}")
