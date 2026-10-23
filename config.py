"""
Configuration file for the Moroccan Road Accident Prevention & Prediction System.
All project settings, API keys, and paths are centralized here.
"""

import os
from pathlib import Path

# ============================================
# PROJECT PATHS
# ============================================
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
EXTERNAL_DATA_DIR = DATA_DIR / "external"
MODELS_DIR = BASE_DIR / "models_output"
CHARTS_DIR = BASE_DIR / "web" / "frontend" / "charts"
MAPS_DIR = BASE_DIR / "web" / "frontend" / "maps"

# Create directories if they don't exist
for d in [RAW_DATA_DIR, PROCESSED_DATA_DIR, EXTERNAL_DATA_DIR, MODELS_DIR, CHARTS_DIR, MAPS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ============================================
# API KEYS (loaded from environment or defaults)
# ============================================
MAPBOX_TOKEN = os.getenv(
    "MAPBOX_TOKEN",
    "pk.eyJ1IjoiYWJkZWJlbiIsImEiOiJjbXBiYW9oNWoyY3I3MnRxenQ5MTM5eTZsIn0.A3EpDEe2AqAlEg7SElPDQw"
)
OPENWEATHER_API_KEY = os.getenv(
    "OPENWEATHER_API_KEY",
    "48afab5bf38fbf80a63dbe2fa97ba6be"
)

# ============================================
# DATABASE SETTINGS
# ============================================
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", 3306)),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "moroccan_accidents"),
    "charset": "utf8mb4",
}

# ============================================
# DATA GENERATION SETTINGS
# ============================================
NUM_RECORDS = 15000  # Number of synthetic accident records to generate
RANDOM_SEED = 42

# Moroccan regions with approximate center coordinates and population weights
REGIONS = {
    "Casablanca-Settat":        {"lat": 33.5731, "lng": -7.5898, "weight": 0.22, "pop": 6862000},
    "Rabat-Salé-Kénitra":       {"lat": 34.0209, "lng": -6.8416, "weight": 0.15, "pop": 4580000},
    "Marrakech-Safi":           {"lat": 31.6295, "lng": -7.9811, "weight": 0.13, "pop": 4520000},
    "Fès-Meknès":              {"lat": 34.0181, "lng": -5.0078, "weight": 0.12, "pop": 4236000},
    "Tanger-Tétouan-Al Hoceïma":{"lat": 35.7595, "lng": -5.8340, "weight": 0.10, "pop": 3556000},
    "Souss-Massa":              {"lat": 30.4278, "lng": -9.5981, "weight": 0.08, "pop": 2676000},
    "Oriental":                 {"lat": 34.6814, "lng": -1.9086, "weight": 0.06, "pop": 2314000},
    "Béni Mellal-Khénifra":     {"lat": 32.3373, "lng": -6.3498, "weight": 0.05, "pop": 2520000},
    "Drâa-Tafilalet":          {"lat": 31.9314, "lng": -4.4285, "weight": 0.04, "pop": 1635000},
    "Guelmim-Oued Noun":        {"lat": 28.9833, "lng": -10.0500, "weight": 0.02, "pop": 433000},
    "Laâyoune-Sakia El Hamra": {"lat": 27.1536, "lng": -13.2033, "weight": 0.02, "pop": 367000},
    "Dakhla-Oued Ed-Dahab":     {"lat": 23.6848, "lng": -15.9580, "weight": 0.01, "pop": 142000},
}

# Major Moroccan roads
MAJOR_ROADS = {
    "N1": {"type": "national", "speed_limit": 100, "lanes": 2, "risk": 0.8},
    "N2": {"type": "national", "speed_limit": 100, "lanes": 2, "risk": 0.6},
    "N6": {"type": "national", "speed_limit": 100, "lanes": 2, "risk": 0.5},
    "N8": {"type": "national", "speed_limit": 100, "lanes": 2, "risk": 0.7},
    "N9": {"type": "national", "speed_limit": 100, "lanes": 2, "risk": 0.75},
    "N10": {"type": "national", "speed_limit": 80, "lanes": 2, "risk": 0.5},
    "N13": {"type": "national", "speed_limit": 80, "lanes": 2, "risk": 0.4},
    "A1": {"type": "autoroute", "speed_limit": 120, "lanes": 4, "risk": 0.6},
    "A2": {"type": "autoroute", "speed_limit": 120, "lanes": 4, "risk": 0.5},
    "A3": {"type": "autoroute", "speed_limit": 120, "lanes": 4, "risk": 0.65},
    "A5": {"type": "autoroute", "speed_limit": 120, "lanes": 4, "risk": 0.45},
    "A7": {"type": "autoroute", "speed_limit": 120, "lanes": 4, "risk": 0.55},
    "R301": {"type": "regional", "speed_limit": 60, "lanes": 2, "risk": 0.35},
    "R401": {"type": "regional", "speed_limit": 60, "lanes": 2, "risk": 0.3},
    "P2000": {"type": "provincial", "speed_limit": 60, "lanes": 1, "risk": 0.5},
    "Urban Road": {"type": "urban", "speed_limit": 40, "lanes": 2, "risk": 0.55},
}

# Accident causes with probabilities (based on NARSA reports)
ACCIDENT_CAUSES = {
    "Excess speed": 0.20,
    "Failure to yield right of way": 0.14,
    "Dangerous overtaking": 0.10,
    "Pedestrian crossing error": 0.09,
    "Distracted driving": 0.08,
    "Following too closely": 0.07,
    "Running red light": 0.06,
    "Driving under influence": 0.05,
    "Vehicle mechanical failure": 0.05,
    "Poor road condition": 0.04,
    "Fatigue / drowsiness": 0.04,
    "Wrong way driving": 0.03,
    "Improper lane change": 0.03,
    "Adverse weather conditions": 0.02,
}

# Vehicle types with probabilities
VEHICLE_TYPES = {
    "Passenger car": 0.45,
    "Motorcycle": 0.18,
    "Truck": 0.10,
    "Bus": 0.05,
    "Van": 0.08,
    "Bicycle": 0.04,
    "Pedestrian involved": 0.06,
    "Taxi": 0.04,
}

# Weather conditions with probabilities
WEATHER_CONDITIONS = {
    "Clear": 0.55,
    "Cloudy": 0.18,
    "Rain": 0.12,
    "Fog": 0.06,
    "Heavy rain": 0.04,
    "Windy": 0.03,
    "Sandstorm": 0.02,
}

# Road conditions
ROAD_CONDITIONS = {
    "Dry": 0.60,
    "Wet": 0.20,
    "Under construction": 0.08,
    "Potholes": 0.07,
    "Gravel": 0.03,
    "Icy": 0.02,
}

# Moroccan public holidays (approximate fixed dates)
MOROCCAN_HOLIDAYS = [
    (1, 1),    # New Year
    (1, 11),   # Independence Manifesto Day
    (5, 1),    # Labour Day
    (7, 30),   # Throne Day
    (8, 14),   # Oued Ed-Dahab Day
    (8, 20),   # Revolution of the King and People
    (8, 21),   # Youth Day
    (11, 6),   # Green March Day
    (11, 18),  # Independence Day
]

# ============================================
# MODEL SETTINGS
# ============================================
MODEL_CONFIG = {
    "test_size": 0.20,
    "cv_folds": 5,
    "random_state": 42,
    "rf_n_estimators": 200,
    "xgb_n_estimators": 200,
    "xgb_max_depth": 6,
    "xgb_learning_rate": 0.1,
    "lstm_epochs": 50,
    "lstm_batch_size": 32,
    "dbscan_eps": 0.05,
    "dbscan_min_samples": 10,
    "kmeans_n_clusters": 15,
}

# ============================================
# ALERT SETTINGS
# ============================================
ALERT_CONFIG = {
    "red_threshold": 0.8,
    "orange_threshold": 0.5,
    "min_confidence": 0.75,
    "cooldown_hours": 6,
    "cluster_time_window_hours": 24,
    "cluster_min_accidents": 3,
    "email_enabled": False,
    "email_smtp": "smtp.gmail.com",
    "email_port": 587,
    "email_user": os.getenv("ALERT_EMAIL_USER", ""),
    "email_password": os.getenv("ALERT_EMAIL_PASSWORD", ""),
}

# ============================================
# VISUALIZATION SETTINGS
# ============================================
VIZ_CONFIG = {
    "color_palette": {
        "primary": "#1B2A4A",
        "secondary": "#C0392B",
        "accent": "#2980B9",
        "success": "#27AE60",
        "warning": "#F39C12",
        "danger": "#E74C3C",
        "light": "#ECF0F1",
        "dark": "#2C3E50",
        "gradient_start": "#1B2A4A",
        "gradient_end": "#2980B9",
    },
    "severity_colors": {
        1: "#27AE60",  # Light - green
        2: "#F39C12",  # Serious - orange
        3: "#E74C3C",  # Fatal - red
    },
    "map_center": [31.7917, -7.0926],  # Center of Morocco
    "map_zoom": 6,
    "max_map_markers": 5000,
}
