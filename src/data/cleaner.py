"""
Data Cleaner Module - Moroccan Road Accident Prevention System
==============================================================
Handles missing values, outliers, encoding, and data quality validation.

Cleaning pipeline:
  1. Handle missing values (median/mode imputation)
  2. Detect and flag outliers (IQR method)
  3. Validate coordinate bounds (Morocco bounding box)
  4. Standardise categorical labels
  5. Generate data quality report
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
import config


# ================================================================
# MOROCCO BOUNDING BOX (lat/lng limits)
# ================================================================
MOROCCO_BOUNDS = {
    "lat_min": 21.0,
    "lat_max": 36.0,
    "lng_min": -17.5,
    "lng_max": -1.0,
}


def load_raw_data(filename: str = "accidents_morocco_raw.csv") -> pd.DataFrame:
    """Load raw CSV from data/raw/ and parse date columns."""
    filepath = config.RAW_DATA_DIR / filename
    df = pd.read_csv(filepath, parse_dates=["date"])
    print(f"[Cleaner] Loaded {len(df):,} rows from {filepath}")
    return df


# ================================================================
# 1. MISSING VALUE HANDLER
# ================================================================

def handle_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """
    Fill missing values using median (numeric) or mode (categorical).
    Drops rows with missing lat/lng. Never drops > 5 % of total rows.
    """
    initial_len = len(df)
    print(f"[Cleaner] Missing values before cleaning:\n{df.isnull().sum()[df.isnull().sum() > 0]}")

    # Drop rows with missing coordinates
    df = df.dropna(subset=["latitude", "longitude"])

    # Numeric columns -> median
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        if df[col].isnull().any():
            median_val = df[col].median()
            df[col] = df[col].fillna(median_val)
            print(f"  -> {col}: filled {df[col].isnull().sum()} NaN with median={median_val}")

    # Categorical columns -> mode
    cat_cols = df.select_dtypes(include=["object", "category"]).columns
    for col in cat_cols:
        if df[col].isnull().any():
            mode_val = df[col].mode()[0]
            df[col] = df[col].fillna(mode_val)
            print(f"  -> {col}: filled NaN with mode='{mode_val}'")

    dropped = initial_len - len(df)
    drop_pct = (dropped / initial_len) * 100
    print(f"[Cleaner] Dropped {dropped} rows ({drop_pct:.2f}%) - limit is 5%")
    assert drop_pct <= 5.0, f"Dropped too many rows! ({drop_pct:.1f}% > 5%)"

    return df.reset_index(drop=True)


# ================================================================
# 2. OUTLIER DETECTION (IQR)
# ================================================================

def detect_outliers_iqr(df: pd.DataFrame, columns: list = None) -> pd.DataFrame:
    """
    Flag outliers using IQR method. Adds 'is_outlier' column.
    Fatal-accident outliers are flagged but NOT removed.
    """
    if columns is None:
        columns = ["num_vehicles", "num_injured", "num_dead",
                    "driver_age", "temperature"]

    df["is_outlier"] = False

    for col in columns:
        if col not in df.columns:
            continue
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower = Q1 - 1.5 * IQR
        upper = Q3 + 1.5 * IQR
        mask = (df[col] < lower) | (df[col] > upper)
        n_outliers = mask.sum()
        df.loc[mask, "is_outlier"] = True
        print(f"[Cleaner] {col}: {n_outliers} outliers detected "
              f"(range [{lower:.1f}, {upper:.1f}])")

    total_outliers = df["is_outlier"].sum()
    print(f"[Cleaner] Total flagged outliers: {total_outliers} "
          f"({total_outliers/len(df)*100:.2f}%)")
    return df


# ================================================================
# 3. COORDINATE VALIDATION
# ================================================================

def validate_coordinates(df: pd.DataFrame) -> pd.DataFrame:
    """Remove records with coordinates outside Morocco."""
    before = len(df)
    mask = (
        (df["latitude"] >= MOROCCO_BOUNDS["lat_min"]) &
        (df["latitude"] <= MOROCCO_BOUNDS["lat_max"]) &
        (df["longitude"] >= MOROCCO_BOUNDS["lng_min"]) &
        (df["longitude"] <= MOROCCO_BOUNDS["lng_max"])
    )
    df = df[mask].reset_index(drop=True)
    print(f"[Cleaner] Coordinate validation: kept {len(df)}/{before} rows")
    return df


# ================================================================
# 4. STANDARDISE LABELS
# ================================================================

def standardise_labels(df: pd.DataFrame) -> pd.DataFrame:
    """Ensure consistent casing and labels for categorical columns."""
    str_cols = ["region", "city", "road_type", "road_condition",
                "weather_condition", "visibility", "accident_cause",
                "vehicle_type", "driver_gender", "day_of_week"]
    for col in str_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    # Map severity to labels for display
    df["severity_label"] = df["severity"].map(
        {1: "Light", 2: "Serious", 3: "Fatal"}
    )
    return df


# ================================================================
# 5. DATA QUALITY REPORT
# ================================================================

def generate_quality_report(df: pd.DataFrame) -> dict:
    """Generate a summary data quality report."""
    report = {
        "total_records": len(df),
        "date_range": f"{df['date'].min()} -> {df['date'].max()}",
        "regions": df["region"].nunique(),
        "missing_values": int(df.isnull().sum().sum()),
        "duplicate_ids": int(df["accident_id"].duplicated().sum()),
        "outliers_flagged": int(df["is_outlier"].sum()) if "is_outlier" in df.columns else 0,
        "severity_distribution": df["severity"].value_counts().to_dict(),
        "columns": list(df.columns),
    }
    print("\n[Cleaner] ── Data Quality Report ──")
    for k, v in report.items():
        print(f"  {k}: {v}")
    return report


# ================================================================
# FULL CLEANING PIPELINE
# ================================================================

def clean_dataset(df: pd.DataFrame = None) -> pd.DataFrame:
    """
    Run the complete cleaning pipeline on raw data.
    Returns a cleaned DataFrame.
    """
    if df is None:
        df = load_raw_data()

    print("\n" + "=" * 60)
    print("  DATA CLEANING PIPELINE")
    print("=" * 60)

    df = handle_missing_values(df)
    df = validate_coordinates(df)
    df = detect_outliers_iqr(df)
    df = standardise_labels(df)
    generate_quality_report(df)

    return df


def save_cleaned_data(df: pd.DataFrame, filename: str = "accidents_morocco_cleaned.csv"):
    """Save cleaned dataset to data/processed/."""
    filepath = config.PROCESSED_DATA_DIR / filename
    df.to_csv(filepath, index=False, encoding="utf-8-sig")
    print(f"[Cleaner] Cleaned dataset saved -> {filepath}  ({len(df):,} rows)")
    return filepath


# ================================================================
# CLI ENTRY POINT
# ================================================================

if __name__ == "__main__":
    df = clean_dataset()
    save_cleaned_data(df)
