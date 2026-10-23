"""
Heatmap Module - Moroccan Road Accident Prevention System
==========================================================
Generates 6 heatmap visualizations using Plotly and Seaborn.

Heatmaps:
  1. Geographic heatmap on Morocco map
  2. Hour × Day-of-Week (GitHub contribution style)
  3. Region × Severity
  4. Weather × Road condition
  5. Month × Hour
  6. Feature correlation matrix
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
import config

SAVE_DIR = config.CHARTS_DIR


def _save_plotly(fig, name: str):
    SAVE_DIR.mkdir(parents=True, exist_ok=True)
    fig.write_html(str(SAVE_DIR / f"{name}.html"), include_plotlyjs="cdn")
    try:
        fig.write_image(str(SAVE_DIR / f"{name}.png"), width=1200, height=700, scale=2)
    except Exception:
        pass  # kaleido may not be installed
    print(f"[Heatmaps] Saved {name}")


def _save_mpl(fig, name: str):
    SAVE_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(str(SAVE_DIR / f"{name}.png"), dpi=150, bbox_inches="tight",
                facecolor="#1B2A4A")
    plt.close()
    print(f"[Heatmaps] Saved {name}.png")


# ================================================================
# 1. GEOGRAPHIC HEATMAP
# ================================================================

def heatmap_geographic(df: pd.DataFrame):
    """Density heatmap of accidents on Morocco map using Mapbox."""
    fig = px.density_mapbox(
        df.sample(min(5000, len(df)), random_state=42),
        lat="latitude", lon="longitude",
        z="severity", radius=15,
        center={"lat": 31.79, "lon": -7.09},
        zoom=5,
        mapbox_style="dark",
        title="🗺️ Carte de Chaleur Géographique des Accidents",
        color_continuous_scale=["#27AE60", "#F39C12", "#E74C3C"],
    )
    fig.update_layout(
        mapbox_accesstoken=config.MAPBOX_TOKEN,
        paper_bgcolor="#1B2A4A",
        font=dict(color="white"),
        height=700,
    )
    _save_plotly(fig, "heatmap_geographic")
    return fig


# ================================================================
# 2. HOUR × DAY HEATMAP (GitHub style)
# ================================================================

def heatmap_hour_day(df: pd.DataFrame):
    """Hour × Day-of-Week heatmap like GitHub contribution graph."""
    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday",
                 "Friday", "Saturday", "Sunday"]
    pivot = df.groupby(["day_of_week", "hour"]).size().unstack(fill_value=0)
    pivot = pivot.reindex(day_order)

    fig = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=[f"{h:02d}:00" for h in pivot.columns],
        y=pivot.index.tolist(),
        colorscale=[[0, "#1B2A4A"], [0.5, "#F39C12"], [1, "#E74C3C"]],
        hovertemplate="Day: %{y}<br>Hour: %{x}<br>Accidents: %{z}<extra></extra>",
    ))
    fig.update_layout(
        title="🕐 Heatmap Heure × Jour de la Semaine",
        template="plotly_dark",
        paper_bgcolor="#1B2A4A",
        plot_bgcolor="#1B2A4A",
        font=dict(color="white"),
        height=400,
    )
    _save_plotly(fig, "heatmap_hour_day")
    return fig


# ================================================================
# 3. REGION × SEVERITY HEATMAP
# ================================================================

def heatmap_region_severity(df: pd.DataFrame):
    """Heatmap of accident counts per region and severity level."""
    df_plot = df.copy()
    df_plot["severity_label"] = df_plot["severity"].map(
        {1: "Light", 2: "Serious", 3: "Fatal"}
    )
    pivot = df_plot.groupby(["region", "severity_label"]).size().unstack(fill_value=0)
    pivot = pivot.reindex(columns=["Light", "Serious", "Fatal"])

    fig = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale=[[0, "#1a3a5c"], [0.5, "#F39C12"], [1, "#E74C3C"]],
        hovertemplate="Region: %{y}<br>Severity: %{x}<br>Count: %{z}<extra></extra>",
    ))
    fig.update_layout(
        title="🗺️ Heatmap Région × Gravité",
        template="plotly_dark",
        paper_bgcolor="#1B2A4A",
        plot_bgcolor="#1B2A4A",
        font=dict(color="white"),
        height=500,
    )
    _save_plotly(fig, "heatmap_region_severity")
    return fig


# ================================================================
# 4. WEATHER × ROAD CONDITION HEATMAP
# ================================================================

def heatmap_weather_road(df: pd.DataFrame):
    """Heatmap of accidents by weather and road condition."""
    pivot = df.groupby(["weather_condition", "road_condition"]).size().unstack(fill_value=0)

    fig = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale=[[0, "#2C3E50"], [0.5, "#2980B9"], [1, "#E74C3C"]],
        hovertemplate="Weather: %{y}<br>Road: %{x}<br>Accidents: %{z}<extra></extra>",
    ))
    fig.update_layout(
        title="🌦️ Heatmap Météo × État de la Route",
        template="plotly_dark",
        paper_bgcolor="#1B2A4A",
        plot_bgcolor="#1B2A4A",
        font=dict(color="white"),
        height=450,
    )
    _save_plotly(fig, "heatmap_weather_road")
    return fig


# ================================================================
# 5. MONTH × HOUR HEATMAP
# ================================================================

def heatmap_month_hour(df: pd.DataFrame):
    """Heatmap of accidents by month and hour."""
    pivot = df.groupby(["month", "hour"]).size().unstack(fill_value=0)
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                   "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    fig = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=[f"{h:02d}:00" for h in pivot.columns],
        y=[month_names[m - 1] for m in pivot.index],
        colorscale=[[0, "#1B2A4A"], [0.3, "#2980B9"], [0.7, "#F39C12"], [1, "#E74C3C"]],
        hovertemplate="Month: %{y}<br>Hour: %{x}<br>Accidents: %{z}<extra></extra>",
    ))
    fig.update_layout(
        title="📅 Heatmap Mois × Heure",
        template="plotly_dark",
        paper_bgcolor="#1B2A4A",
        plot_bgcolor="#1B2A4A",
        font=dict(color="white"),
        height=450,
    )
    _save_plotly(fig, "heatmap_month_hour")
    return fig


# ================================================================
# 6. FEATURE CORRELATION HEATMAP
# ================================================================

def heatmap_correlation(df: pd.DataFrame):
    """Correlation matrix heatmap of all numeric features."""
    numeric_cols = [
        "severity", "num_vehicles", "num_injured", "num_dead",
        "driver_age", "hour", "month", "temperature",
        "is_weekend", "is_rush_hour", "is_night",
        "road_risk_score", "weather_risk_score", "time_risk_score",
        "combined_risk_score",
    ]
    cols = [c for c in numeric_cols if c in df.columns]
    corr = df[cols].corr()

    fig, ax = plt.subplots(figsize=(14, 10))
    fig.patch.set_facecolor("#1B2A4A")
    ax.set_facecolor("#1B2A4A")

    mask = np.triu(np.ones_like(corr, dtype=bool))
    cmap = sns.diverging_palette(220, 10, as_cmap=True)
    sns.heatmap(corr, mask=mask, cmap=cmap, vmin=-1, vmax=1,
                annot=True, fmt=".2f", linewidths=0.5,
                ax=ax, square=True,
                cbar_kws={"shrink": 0.8},
                annot_kws={"size": 8, "color": "white"})
    ax.set_title("Matrice de Corrélation des Caractéristiques",
                 fontsize=14, color="white", pad=20)
    ax.tick_params(colors="white")

    _save_mpl(fig, "heatmap_correlation")
    return fig


# ================================================================
# GENERATE ALL HEATMAPS
# ================================================================

def generate_all_heatmaps(df: pd.DataFrame):
    """Generate all 6 heatmap visualizations."""
    print(f"\n{'=' * 60}")
    print(f"  GENERATING ALL HEATMAPS")
    print(f"{'=' * 60}")

    heatmap_geographic(df)
    heatmap_hour_day(df)
    heatmap_region_severity(df)
    heatmap_weather_road(df)
    heatmap_month_hour(df)
    heatmap_correlation(df)

    print(f"\n[Heatmaps] All heatmaps saved to {SAVE_DIR}")


if __name__ == "__main__":
    filepath = config.PROCESSED_DATA_DIR / "accidents_morocco_processed.csv"
    if filepath.exists():
        df = pd.read_csv(filepath, parse_dates=["date"])
        generate_all_heatmaps(df)
