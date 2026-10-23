"""
Feature Engineering Module - Moroccan Road Accident Prevention System
=====================================================================
Creates derived features, encodes categoricals, scales numerics, and
applies SMOTE to handle class imbalance before model training.

New features created:
  - is_weekend, is_rush_hour, is_holiday, is_night
  - season (spring/summer/autumn/winter)
  - road_risk_score, weather_risk_score, time_risk_score
  - combined_risk_score
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder, StandardScaler
from imblearn.over_sampling import SMOTE

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
import config


# ================================================================
# 1. TEMPORAL FEATURES
# ================================================================

def add_temporal_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add time-based boolean and categorical features."""

    # Ensure datetime columns
    df["date"] = pd.to_datetime(df["date"])
    if "hour" not in df.columns:
        df["hour"] = df["time"].apply(lambda t: int(str(t).split(":")[0]))

    # Is weekend (Saturday=5, Sunday=6 in Morocco; Friday is also special)
    df["day_of_week_num"] = df["date"].dt.dayofweek
    df["is_weekend"] = df["day_of_week_num"].isin([4, 5, 6]).astype(int)  # Fri-Sun

    # Rush hour: 7-9, 12-14, 17-20
    df["is_rush_hour"] = df["hour"].apply(
        lambda h: 1 if h in range(7, 10) or h in range(12, 15) or h in range(17, 21) else 0
    )

    # Night driving (21:00 - 06:00)
    df["is_night"] = df["hour"].apply(lambda h: 1 if h >= 21 or h <= 5 else 0)

    # Season
    def get_season(month):
        if month in (3, 4, 5):
            return "Spring"
        elif month in (6, 7, 8):
            return "Summer"
        elif month in (9, 10, 11):
            return "Autumn"
        return "Winter"

    df["season"] = df["month"].apply(get_season)

    # Is holiday
    holidays = set(config.MOROCCAN_HOLIDAYS)
    df["is_holiday"] = df["date"].apply(
        lambda d: 1 if (d.month, d.day) in holidays else 0
    )

    print(f"[Processor] Added temporal features: is_weekend, is_rush_hour, "
          f"is_night, season, is_holiday")
    return df


# ================================================================
# 2. RISK SCORES
# ================================================================

def add_risk_scores(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate composite risk scores from historical patterns."""

    # Road risk score - based on historical severity per road
    road_risk = df.groupby("road_name")["severity"].mean()
    road_risk_norm = (road_risk - road_risk.min()) / (road_risk.max() - road_risk.min() + 1e-9)
    df["road_risk_score"] = df["road_name"].map(road_risk_norm).fillna(0.5).round(3)

    # Weather risk score
    weather_severity = {
        "Clear": 0.1, "Cloudy": 0.2, "Windy": 0.4,
        "Rain": 0.6, "Fog": 0.7, "Heavy rain": 0.85, "Sandstorm": 0.9,
    }
    df["weather_risk_score"] = df["weather_condition"].map(weather_severity).fillna(0.3).round(3)

    # Time risk score - based on historical severity per hour
    hour_risk = df.groupby("hour")["severity"].mean()
    hour_risk_norm = (hour_risk - hour_risk.min()) / (hour_risk.max() - hour_risk.min() + 1e-9)
    df["time_risk_score"] = df["hour"].map(hour_risk_norm).fillna(0.5).round(3)

    # Region risk score
    region_risk = df.groupby("region")["severity"].mean()
    region_risk_norm = (region_risk - region_risk.min()) / (region_risk.max() - region_risk.min() + 1e-9)
    df["region_risk_score"] = df["region"].map(region_risk_norm).fillna(0.5).round(3)

    # Combined risk score (weighted average)
    df["combined_risk_score"] = (
        0.30 * df["road_risk_score"] +
        0.25 * df["weather_risk_score"] +
        0.25 * df["time_risk_score"] +
        0.20 * df["region_risk_score"]
    ).round(3)

    print(f"[Processor] Added risk scores: road, weather, time, region, combined")
    return df


# ================================================================
# 3. CATEGORICAL ENCODING
# ================================================================

def encode_categoricals(df: pd.DataFrame) -> tuple:
    """
    Encode categorical variables for ML.
    Returns (encoded_df, encoders_dict).
    """
    encoders = {}

    # Ordinal encoding (LabelEncoder) for ordered categories
    ordinal_cols = ["visibility", "road_condition", "severity_label"]
    for col in ordinal_cols:
        if col in df.columns:
            le = LabelEncoder()
            df[f"{col}_encoded"] = le.fit_transform(df[col].astype(str))
            encoders[col] = le

    # Label encoding for nominal categories used as features
    nominal_cols = ["region", "city", "road_type", "weather_condition",
                    "accident_cause", "vehicle_type", "driver_gender",
                    "season", "day_of_week"]
    for col in nominal_cols:
        if col in df.columns:
            le = LabelEncoder()
            df[f"{col}_encoded"] = le.fit_transform(df[col].astype(str))
            encoders[col] = le

    print(f"[Processor] Encoded {len(encoders)} categorical columns")
    return df, encoders


# ================================================================
# 4. FEATURE SCALING
# ================================================================

def scale_features(df: pd.DataFrame, feature_cols: list = None) -> tuple:
    """
    Apply StandardScaler to numeric features.
    Returns (df_with_scaled, scaler, feature_cols).
    """
    if feature_cols is None:
        feature_cols = [
            "latitude", "longitude", "temperature", "num_vehicles",
            "driver_age", "hour", "month", "road_risk_score",
            "weather_risk_score", "time_risk_score", "combined_risk_score",
        ]
    # Filter to columns that exist
    feature_cols = [c for c in feature_cols if c in df.columns]

    scaler = StandardScaler()
    scaled_values = scaler.fit_transform(df[feature_cols])

    # Store scaled values with _scaled suffix (keep originals for viz)
    for i, col in enumerate(feature_cols):
        df[f"{col}_scaled"] = scaled_values[:, i]

    print(f"[Processor] Scaled {len(feature_cols)} features with StandardScaler")
    return df, scaler, feature_cols


# ================================================================
# 5. PREPARE ML DATASETS
# ================================================================

def prepare_ml_features(df: pd.DataFrame) -> tuple:
    """
    Prepare feature matrix X and target y for severity prediction.
    Returns (X, y, feature_names).
    """
    feature_cols = [
        "hour", "month", "day_of_week_num", "is_weekend", "is_rush_hour",
        "is_night", "is_holiday", "num_vehicles", "driver_age",
        "road_risk_score", "weather_risk_score", "time_risk_score",
        "combined_risk_score", "region_encoded", "road_type_encoded",
        "weather_condition_encoded", "vehicle_type_encoded",
        "driver_gender_encoded", "season_encoded",
        "latitude", "longitude", "temperature",
    ]
    # Filter to existing columns
    feature_cols = [c for c in feature_cols if c in df.columns]

    X = df[feature_cols].copy()
    y = df["severity"].copy()

    print(f"[Processor] ML feature matrix: {X.shape[0]} samples × {X.shape[1]} features")
    print(f"[Processor] Target distribution: {y.value_counts().to_dict()}")
    return X, y, feature_cols


def apply_smote(X: pd.DataFrame, y: pd.Series, random_state: int = 42) -> tuple:
    """
    Apply SMOTE oversampling to balance severity classes.
    Returns (X_resampled, y_resampled).
    """
    print(f"[Processor] Before SMOTE: {y.value_counts().to_dict()}")
    smote = SMOTE(random_state=random_state)
    X_res, y_res = smote.fit_resample(X, y)
    print(f"[Processor] After SMOTE:  { pd.Series(y_res).value_counts().to_dict()}")
    return X_res, y_res


# ================================================================
# FULL PROCESSING PIPELINE
# ================================================================

def process_dataset(df: pd.DataFrame = None) -> pd.DataFrame:
    """Run the full feature engineering pipeline."""
    if df is None:
        filepath = config.PROCESSED_DATA_DIR / "accidents_morocco_cleaned.csv"
        df = pd.read_csv(filepath, parse_dates=["date"])
        print(f"[Processor] Loaded {len(df):,} cleaned rows")

    print("\n" + "=" * 60)
    print("  FEATURE ENGINEERING PIPELINE")
    print("=" * 60)

    df = add_temporal_features(df)
    df = add_risk_scores(df)
    df, encoders = encode_categoricals(df)
    df, scaler, scaled_cols = scale_features(df)

    return df


def save_processed_data(df: pd.DataFrame, filename: str = "accidents_morocco_processed.csv"):
    """Save fully processed dataset to data/processed/."""
    filepath = config.PROCESSED_DATA_DIR / filename
    df.to_csv(filepath, index=False, encoding="utf-8-sig")
    print(f"[Processor] Processed dataset saved -> {filepath}  ({len(df):,} rows)")
    return filepath


# ================================================================
# CLI ENTRY POINT
# ================================================================

if __name__ == "__main__":
    df = process_dataset()
    save_processed_data(df)
