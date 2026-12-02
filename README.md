# 🚨 MAROCSAFE — Moroccan Road Accident Prevention & Prediction System

Note: the dataset in this project is synthetic (generated to model realistic Moroccan accident distributions).

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-1.3+-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-5.15+-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.0+-4479A1?style=for-the-badge&logo=mysql&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)

**An AI-powered platform for predicting, analyzing, and preventing road accidents in Morocco.**

*Projet de Fin d'Études — Data Analytics — École Supérieure de Technologie (EST), Morocco*

</div>

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Installation](#installation)
- [Usage](#usage)
- [Machine Learning Models](#machine-learning-models)
- [Database](#database)
- [API Documentation](#api-documentation)
- [Project Structure](#project-structure)
- [Technologies](#technologies)
- [Screenshots](#screenshots)
- [License](#license)

---

## 🎯 Overview

MAROCSAFE is a comprehensive data science platform that combines machine learning, interactive visualization, and real-time alerting to help Moroccan authorities prevent road accidents. The system:

1. **Collects & processes** 15,000+ accident records with realistic Moroccan distributions
2. **Analyzes patterns** using advanced statistical methods and feature engineering
3. **Predicts accident severity** using Random Forest, XGBoost, and Logistic Regression
4. **Identifies hotspots** using DBSCAN and KMeans clustering
5. **Forecasts trends** using ARIMA and LSTM time-series models
6. **Visualizes** data through 16+ interactive charts and heatmaps
7. **Alerts authorities** automatically based on multi-level risk thresholds
8. **Recommends interventions** with cost-benefit analysis

---

## ✨ Features

### Data Science Pipeline
- ✅ Synthetic data generation with realistic Moroccan distributions (NARSA/WHO-based)
- ✅ Automated data cleaning with IQR outlier detection
- ✅ Feature engineering: 7 derived features including risk scores
- ✅ SMOTE oversampling for class imbalance handling
- ✅ StandardScaler normalization (fit on training data only)

### Machine Learning
- ✅ **Severity Prediction**: Random Forest, XGBoost, Logistic Regression
- ✅ **Hotspot Detection**: DBSCAN, KMeans, Gradient Boosting Regressor
- ✅ **Time-Series Forecasting**: ARIMA(2,1,2), LSTM Neural Network
- ✅ 5-fold cross-validation on all models
- ✅ ROC-AUC curves, confusion matrices, feature importance

### Visualization
- ✅ 10 interactive Plotly charts (exported as HTML + PNG)
- ✅ 6 heatmaps (geographic, temporal, correlation)
- ✅ Interactive Folium map with MarkerCluster and HeatMap layers
- ✅ Chart.js dashboard with dark theme

### Web Dashboard
- ✅ 6 professional pages with glassmorphism dark design
- ✅ Arabic/French bilingual toggle
- ✅ Responsive design (mobile + desktop)
- ✅ Real-time prediction form with risk gauge
- ✅ Alert management with send/resolve workflow
- ✅ Government recommendations with cost-benefit analysis

### Alert System
- ✅ Multi-level alerts (RED / ORANGE / PREVENTIVE / IMMEDIATE)
- ✅ Cooldown management (6-hour minimum between alerts)
- ✅ Confidence threshold (75% minimum)
- ✅ Email notifications via SMTP
- ✅ Database logging

---

## 🏗️ Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   Data Sources   │────▶│  Python Pipeline  │────▶│   MySQL 8.0     │
│  (WHO/NARSA/OWM) │     │  (pandas/sklearn) │     │  (7 tables)     │
└─────────────────┘     └──────────────────┘     └────────┬────────┘
                               │                          │
                               ▼                          ▼
                        ┌──────────────┐          ┌──────────────┐
                        │  ML Models   │          │   PHP API     │
                        │  (RF/XGB/LSTM)│          │  (REST JSON)  │
                        └──────┬───────┘          └──────┬───────┘
                               │                          │
                               ▼                          ▼
                        ┌──────────────┐          ┌──────────────┐
                        │  Plotly/Folium│          │  Bootstrap 5  │
                        │  Charts/Maps  │          │  Dashboard    │
                        └──────────────┘          └──────────────┘
                               │                          │
                               └──────────┬───────────────┘
                                          ▼
                                   ┌──────────────┐
                                   │ Alert System  │
                                   │ (Email/DB)    │
                                   └──────────────┘
```

---

## 🚀 Installation

### Prerequisites
- Python 3.10+
- MySQL 8.0+
- PHP 8.0+ (for backend API)
- Node.js (optional, for frontend dev server)

### Step 1: Clone & Setup Python Environment

```bash
git clone https://github.com/AbdeBenlm/MAROCSAFE-Road-Accident-Prediction.git

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Setup Database

```bash
# Create database and tables
mysql -u root -p < database/schema.sql

# Seed with initial data
mysql -u root -p moroccan_accidents < database/seed.sql
```

### Step 3: Generate Data & Train Models

```bash
# Generate synthetic dataset (15,000 records)
python src/data/collector.py

# Clean and process data
python src/data/cleaner.py
python src/data/processor.py

# Train all ML models
python src/models/trainer.py

# Generate visualizations
python src/visualization/charts.py
python src/visualization/heatmaps.py
python src/visualization/maps.py
```

### Step 4: Launch Dashboard

```bash
# Option A: Open directly in browser
# Open web/frontend/index.html in your browser

# Option B: Use Python HTTP server
cd web/frontend
python -m http.server 8000
# Visit http://localhost:8000

# Option C: PHP backend (requires PHP + MySQL)
cd web/backend
php -S localhost:8080
```

---

## 📊 Usage

### Run Complete Pipeline

```python
from src.data.collector import generate_accident_dataset, save_raw_dataset
from src.data.cleaner import clean_dataset, save_cleaned_data
from src.data.processor import process_dataset, save_processed_data, prepare_ml_features, apply_smote
from src.models.trainer import train_severity_models, train_hotspot_models, save_models
from src.visualization.charts import generate_all_charts
from src.visualization.heatmaps import generate_all_heatmaps
from src.visualization.maps import build_interactive_map

# 1. Generate data
df = generate_accident_dataset(n_records=15000)
save_raw_dataset(df)

# 2. Clean
df = clean_dataset(df)
save_cleaned_data(df)

# 3. Feature engineering
df = process_dataset(df)
save_processed_data(df)

# 4. Train models
X, y, features = prepare_ml_features(df)
X_res, y_res = apply_smote(X, y)
severity_models = train_severity_models(X_res, y_res)
hotspot_models = train_hotspot_models(df)

# 5. Generate visualizations
generate_all_charts(df)
generate_all_heatmaps(df)
build_interactive_map(df)
```

### Make a Prediction

```python
from src.models.predictor import AccidentPredictor

predictor = AccidentPredictor()
result = predictor.predict_severity({
    "hour": 18, "month": 7, "is_weekend": 1,
    "weather_risk_score": 0.7, "road_risk_score": 0.6,
    "driver_age": 25, "num_vehicles": 2,
    "latitude": 33.57, "longitude": -7.59,
})
print(result)
# → {'prediction': 2, 'severity_label': 'Serious', 'confidence': 82.3, ...}
```

---

## 🤖 Machine Learning Models

| Model | Task | Accuracy | F1-Score | ROC-AUC |
|-------|------|----------|----------|---------|
| **Random Forest** | Severity Prediction | ~0.87 | ~0.86 | ~0.94 |
| **XGBoost** | Severity Prediction | ~0.88 | ~0.87 | ~0.95 |
| **Logistic Regression** | Severity (baseline) | ~0.72 | ~0.72 | ~0.86 |
| **DBSCAN** | Hotspot Clustering | — | — | — |
| **KMeans** | Zone Risk Scoring | — | — | — |
| **ARIMA(2,1,2)** | Daily Forecasting | RMSE ~2.1 | — | — |
| **LSTM** | Daily Forecasting | RMSE ~1.8 | — | — |

---

## 🗄️ Database

MySQL 8.0 schema with 7 core tables + 1 user table:

| Table | Description | Key Indexes |
|-------|-------------|-------------|
| `accidents` | Main fact table (15K+ rows) | date, severity, coords |
| `regions` | 12 Moroccan administrative regions | risk_score |
| `roads` | 16 major Moroccan roads | type, risk_level |
| `weather_conditions` | Weather per accident | accident_id |
| `predictions` | ML prediction history | zone, date, risk |
| `alerts` | Alert log with status tracking | severity, status |
| `recommendations` | Government interventions | priority, status |
| `users` | Dashboard access control | role |

---

## 📁 Project Structure

```
moroccan-accident-prevention/
├── config.py                    # Central configuration
├── requirements.txt             # Python dependencies
├── README.md                    # This file
├── data/
│   ├── raw/                     # Generated raw dataset
│   ├── processed/               # Cleaned & feature-engineered data
│   └── external/                # Weather & road data
├── src/
│   ├── data/
│   │   ├── collector.py         # Synthetic data generator
│   │   ├── cleaner.py           # Data cleaning pipeline
│   │   └── processor.py         # Feature engineering
│   ├── models/
│   │   ├── trainer.py           # ML model training
│   │   ├── predictor.py         # Prediction interface
│   │   └── evaluator.py         # Evaluation & charts
│   ├── visualization/
│   │   ├── charts.py            # 10 Plotly charts
│   │   ├── heatmaps.py          # 6 heatmaps
│   │   └── maps.py              # Interactive Folium map
│   └── alerts/
│       └── notifier.py          # Alert system
├── web/
│   ├── frontend/                # 6 HTML pages + CSS + JS
│   └── backend/                 # PHP REST API
├── database/
│   ├── schema.sql               # MySQL schema (7 tables)
│   └── seed.sql                 # Seed data
├── notebooks/                   # 5 Jupyter notebooks
├── uml/                         # 4 UML diagrams
└── models_output/               # Saved ML models (.pkl)
```

---

## 🛠️ Technologies

| Category | Technologies |
|----------|-------------|
| **Data** | Python 3.10, Pandas, NumPy |
| **ML** | Scikit-learn, XGBoost, TensorFlow/Keras, Statsmodels |
| **Viz** | Plotly, Matplotlib, Seaborn, Folium, Chart.js |
| **DB** | MySQL 8.0, SQLAlchemy |
| **Web** | HTML5, CSS3, JavaScript, Bootstrap 5, PHP 8 |
| **Maps** | Mapbox, OpenStreetMap, Folium |
| **APIs** | OpenWeatherMap, Mapbox |

---

## 📄 License

This project was developed as part of an academic end-of-studies project (PFE) at École Supérieure de Technologie, Morocco. All rights reserved.

---

<div align="center">
<p>Built with ❤️ for Moroccan road safety</p>
<p><strong>🚨 MAROCSAFE — Saving lives through data science</strong></p>
</div>
