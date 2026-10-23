"""
Data Collector Module - Moroccan Road Accident Prevention System
================================================================
Generates a realistic synthetic dataset of 15,000+ Moroccan road accidents
using statistical distributions derived from WHO & NARSA official reports.

The generator models:
  - Temporal patterns  (rush hours, weekends, seasonal variation)
  - Spatial patterns    (urban/rural split, regional population weights)
  - Causal patterns     (speed, DUI, weather correlation)
  - Severity outcomes   (light / serious / fatal proportions)
"""

import os
import sys
import random
import hashlib
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from tqdm import tqdm

# Add project root to path so config is importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
import config


# ================================================================
# HELPER FUNCTIONS
# ================================================================

def _weighted_choice(choices_dict: dict) -> str:
    """Pick a random key from a dict whose values are probabilities."""
    items = list(choices_dict.keys())
    weights = list(choices_dict.values())
    return random.choices(items, weights=weights, k=1)[0]


def _generate_accident_time() -> tuple:
    """
    Generate a realistic accident hour using a trimodal distribution
    matching Moroccan traffic patterns (morning, noon, evening rush).
    Returns (hour, minute).
    """
    # Rush-hour weight distribution (0-23)
    hour_weights = [
        1, 1, 0.5, 0.3, 0.3, 0.5,     # 00-05  (night)
        2, 5, 7, 4, 3, 3,              # 06-11  (morning rush peaks at 8)
        5, 6, 4, 3, 3, 5,              # 12-17  (noon rush + afternoon)
        8, 7, 5, 3, 2, 1,              # 18-23  (evening rush peaks at 18)
    ]
    hour = random.choices(range(24), weights=hour_weights, k=1)[0]
    minute = random.randint(0, 59)
    return hour, minute


def _jitter_coords(lat: float, lng: float, radius_km: float = 30.0) -> tuple:
    """Add random GPS noise around a center point (≈ radius_km)."""
    # ~0.009 degrees ≈ 1 km
    delta = radius_km * 0.009
    new_lat = lat + random.uniform(-delta, delta)
    new_lng = lng + random.uniform(-delta, delta)
    return round(new_lat, 6), round(new_lng, 6)


def _severity_from_cause_and_road(cause: str, road_type: str) -> int:
    """
    Determine accident severity (1=light, 2=serious, 3=fatal) based on
    cause and road type. Fatal accidents are ~6 % matching NARSA stats.
    """
    base_fatal_prob = 0.06
    base_serious_prob = 0.24

    # Adjust based on cause
    high_severity_causes = {"Excess speed", "Driving under influence",
                            "Wrong way driving", "Dangerous overtaking"}
    if cause in high_severity_causes:
        base_fatal_prob += 0.05
        base_serious_prob += 0.08

    # Adjust based on road type
    if road_type == "autoroute":
        base_fatal_prob += 0.04
    elif road_type == "national":
        base_fatal_prob += 0.02

    r = random.random()
    if r < base_fatal_prob:
        return 3
    elif r < base_fatal_prob + base_serious_prob:
        return 2
    return 1


def _casualties_from_severity(severity: int) -> tuple:
    """Generate realistic (num_injured, num_dead) from severity level."""
    if severity == 3:
        dead = random.choices([1, 2, 3, 4, 5], weights=[50, 25, 15, 7, 3], k=1)[0]
        injured = random.randint(0, 8)
    elif severity == 2:
        dead = 0
        injured = random.randint(1, 6)
    else:
        dead = 0
        injured = random.choices([0, 1, 2], weights=[30, 50, 20], k=1)[0]
    return injured, dead


def _weather_for_month(month: int) -> str:
    """Pick weather condition biased by Moroccan seasonal patterns."""
    if month in (6, 7, 8):  # Summer - mostly clear
        weights = {"Clear": 0.75, "Cloudy": 0.10, "Rain": 0.02,
                   "Fog": 0.01, "Heavy rain": 0.00, "Windy": 0.05, "Sandstorm": 0.07}
    elif month in (11, 12, 1, 2):  # Winter - more rain/fog
        weights = {"Clear": 0.30, "Cloudy": 0.25, "Rain": 0.22,
                   "Fog": 0.10, "Heavy rain": 0.08, "Windy": 0.04, "Sandstorm": 0.01}
    else:  # Spring / autumn
        weights = config.WEATHER_CONDITIONS
    return _weighted_choice(weights)


def _temperature_for_month_and_region(month: int, lat: float) -> float:
    """Approximate temperature in °C based on month and latitude."""
    # Base monthly averages for central Morocco (~32°N)
    monthly_base = {1: 12, 2: 14, 3: 16, 4: 18, 5: 22, 6: 27,
                    7: 32, 8: 31, 9: 27, 10: 22, 11: 16, 12: 13}
    temp = monthly_base.get(month, 20)
    # Southern Morocco is warmer
    temp += (32 - lat) * 0.5
    # Add daily noise
    temp += random.uniform(-4, 4)
    return round(temp, 1)


# ================================================================
# MAIN DATA GENERATOR
# ================================================================

def generate_accident_dataset(
    n_records: int = config.NUM_RECORDS,
    seed: int = config.RANDOM_SEED,
    start_year: int = 2019,
    end_year: int = 2024,
) -> pd.DataFrame:
    """
    Generate a realistic synthetic dataset of Moroccan road accidents.

    Parameters
    ----------
    n_records : int
        Number of accident records to generate.
    seed : int
        Random seed for reproducibility.
    start_year / end_year : int
        Date range for generated accidents.

    Returns
    -------
    pd.DataFrame  - columns match the project specification.
    """
    random.seed(seed)
    np.random.seed(seed)

    records = []
    region_names = list(config.REGIONS.keys())
    region_weights = [config.REGIONS[r]["weight"] for r in region_names]
    road_names = list(config.MAJOR_ROADS.keys())

    # Pre-compute date range
    start_date = datetime(start_year, 1, 1)
    end_date = datetime(end_year, 12, 31)
    total_days = (end_date - start_date).days

    print(f"[Collector] Generating {n_records:,} synthetic accident records...")

    for i in tqdm(range(n_records), desc="Generating accidents"):
        # ── Unique ID ──
        accident_id = f"ACC-{i+1:06d}"

        # ── Date & Time ──
        day_offset = random.randint(0, total_days)
        accident_date = start_date + timedelta(days=day_offset)
        hour, minute = _generate_accident_time()
        accident_time = f"{hour:02d}:{minute:02d}:00"

        # ── Region & Coordinates ──
        region = random.choices(region_names, weights=region_weights, k=1)[0]
        region_info = config.REGIONS[region]
        lat, lng = _jitter_coords(region_info["lat"], region_info["lng"])

        # ── City (simplified - major city per region) ──
        city_map = {
            "Casablanca-Settat": ["Casablanca", "Settat", "Mohammedia", "El Jadida"],
            "Rabat-Salé-Kénitra": ["Rabat", "Salé", "Kénitra", "Témara"],
            "Marrakech-Safi": ["Marrakech", "Safi", "Essaouira", "El Kelâa"],
            "Fès-Meknès": ["Fès", "Meknès", "Taza", "Ifrane"],
            "Tanger-Tétouan-Al Hoceïma": ["Tanger", "Tétouan", "Al Hoceïma", "Chefchaouen"],
            "Souss-Massa": ["Agadir", "Tiznit", "Taroudant", "Inezgane"],
            "Oriental": ["Oujda", "Nador", "Berkane", "Jerada"],
            "Béni Mellal-Khénifra": ["Béni Mellal", "Khénifra", "Fquih Ben Salah"],
            "Drâa-Tafilalet": ["Errachidia", "Ouarzazate", "Midelt"],
            "Guelmim-Oued Noun": ["Guelmim", "Tan-Tan", "Sidi Ifni"],
            "Laâyoune-Sakia El Hamra": ["Laâyoune", "Boujdour"],
            "Dakhla-Oued Ed-Dahab": ["Dakhla"],
        }
        city = random.choice(city_map.get(region, ["Unknown"]))

        # ── Road ──
        road_name = random.choice(road_names)
        road_info = config.MAJOR_ROADS[road_name]
        road_type = road_info["type"]
        road_condition = _weighted_choice(config.ROAD_CONDITIONS)

        # ── Weather ──
        month = accident_date.month
        weather = _weather_for_month(month)
        temperature = _temperature_for_month_and_region(month, lat)
        visibility_map = {"Clear": "Good", "Cloudy": "Good", "Rain": "Moderate",
                          "Fog": "Poor", "Heavy rain": "Poor", "Windy": "Moderate",
                          "Sandstorm": "Very poor"}
        visibility = visibility_map.get(weather, "Good")

        # ── Cause & Severity ──
        cause = _weighted_choice(config.ACCIDENT_CAUSES)
        severity = _severity_from_cause_and_road(cause, road_type)
        num_injured, num_dead = _casualties_from_severity(severity)

        # ── Vehicles ──
        num_vehicles = random.choices([1, 2, 3, 4, 5],
                                      weights=[20, 45, 20, 10, 5], k=1)[0]
        vehicle_type = _weighted_choice(config.VEHICLE_TYPES)

        # ── Driver demographics ──
        # Age distribution peaks at 25-35 (young driver risk)
        driver_age = int(np.clip(np.random.normal(32, 10), 18, 75))
        driver_gender = random.choices(["Male", "Female"],
                                       weights=[0.82, 0.18], k=1)[0]

        records.append({
            "accident_id": accident_id,
            "date": accident_date.strftime("%Y-%m-%d"),
            "time": accident_time,
            "latitude": lat,
            "longitude": lng,
            "region": region,
            "city": city,
            "road_name": road_name,
            "road_type": road_type,
            "road_condition": road_condition,
            "weather_condition": weather,
            "visibility": visibility,
            "temperature": temperature,
            "num_vehicles": num_vehicles,
            "num_injured": num_injured,
            "num_dead": num_dead,
            "accident_cause": cause,
            "severity": severity,
            "vehicle_type": vehicle_type,
            "driver_age": driver_age,
            "driver_gender": driver_gender,
        })

    df = pd.DataFrame(records)

    # ── Derived columns ──
    df["date"] = pd.to_datetime(df["date"])
    df["hour"] = df["time"].apply(lambda t: int(t.split(":")[0]))
    df["day_of_week"] = df["date"].dt.day_name()
    df["month"] = df["date"].dt.month
    df["year"] = df["date"].dt.year

    print(f"[Collector] Generated {len(df):,} records "
          f"({df['severity'].value_counts().to_dict()})")
    return df


# ================================================================
# WEATHER DATA ENRICHMENT (OpenWeatherMap API)
# ================================================================

def fetch_weather_for_location(lat: float, lng: float) -> dict:
    """
    Fetch current weather from OpenWeatherMap API.
    Returns a dict with temperature, humidity, wind_speed, description.
    Falls back to empty dict on failure.
    """
    import requests
    try:
        url = (
            f"https://api.openweathermap.org/data/2.5/weather"
            f"?lat={lat}&lon={lng}&appid={config.OPENWEATHER_API_KEY}"
            f"&units=metric&lang=fr"
        )
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        return {
            "temperature": data["main"]["temp"],
            "humidity": data["main"]["humidity"],
            "wind_speed": data["wind"]["speed"],
            "description": data["weather"][0]["description"],
            "visibility": data.get("visibility", 10000),
        }
    except Exception as e:
        print(f"[Collector] Weather API error: {e}")
        return {}


# ================================================================
# SAVE FUNCTIONS
# ================================================================

def save_raw_dataset(df: pd.DataFrame, filename: str = "accidents_morocco_raw.csv"):
    """Save the raw generated dataset to data/raw/."""
    filepath = config.RAW_DATA_DIR / filename
    df.to_csv(filepath, index=False, encoding="utf-8-sig")
    print(f"[Collector] Raw dataset saved -> {filepath}  ({len(df):,} rows)")
    return filepath


# ================================================================
# CLI ENTRY POINT
# ================================================================

if __name__ == "__main__":
    df = generate_accident_dataset()
    save_raw_dataset(df)
    print("\n[Collector] Dataset summary:")
    print(df.describe(include="all").to_string())
