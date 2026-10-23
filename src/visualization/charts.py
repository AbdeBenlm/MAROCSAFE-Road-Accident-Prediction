"""
Charts Module - Moroccan Road Accident Prevention System
=========================================================
Generates 10+ publication-quality charts using Plotly and Matplotlib.
All charts are exported as both PNG and interactive HTML.

Charts:
  1. Accidents by hour of day
  2. Accidents by day of week
  3. Accidents by month
  4. Accidents by region
  5. Severity distribution (pie)
  6. Accident causes (treemap)
  7. Age vs severity (box plot)
  8. Weather vs accidents (grouped bar)
  9. Year-over-year trend
 10. Feature importance (from ML model)
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
import config

COLORS = config.VIZ_CONFIG["color_palette"]
SEV_COLORS = config.VIZ_CONFIG["severity_colors"]
SAVE_DIR = config.CHARTS_DIR


def _save_chart(fig, name: str):
    """Save chart as both HTML and PNG."""
    SAVE_DIR.mkdir(parents=True, exist_ok=True)
    fig.write_html(str(SAVE_DIR / f"{name}.html"), include_plotlyjs="cdn")
    fig.write_image(str(SAVE_DIR / f"{name}.png"), width=1200, height=600, scale=2)
    print(f"[Charts] Saved {name}.html + .png")


# ================================================================
# 1. ACCIDENTS BY HOUR
# ================================================================

def chart_accidents_by_hour(df: pd.DataFrame):
    """Bar chart showing accident distribution by hour of day."""
    hourly = df.groupby("hour").size().reset_index(name="count")

    fig = px.bar(
        hourly, x="hour", y="count",
        title="🕐 Distribution des Accidents par Heure / توزيع الحوادث حسب الساعة",
        labels={"hour": "Hour of Day", "count": "Number of Accidents"},
        color="count",
        color_continuous_scale=["#2980B9", "#E74C3C"],
    )
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#1B2A4A",
        plot_bgcolor="#1B2A4A",
        font=dict(color="white"),
        xaxis=dict(dtick=1),
    )
    _save_chart(fig, "accidents_by_hour")
    return fig


# ================================================================
# 2. ACCIDENTS BY DAY OF WEEK
# ================================================================

def chart_accidents_by_day(df: pd.DataFrame):
    """Bar chart of accidents per day of week."""
    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday",
                 "Friday", "Saturday", "Sunday"]
    daily = df["day_of_week"].value_counts().reindex(day_order).reset_index()
    daily.columns = ["day", "count"]

    fig = px.bar(
        daily, x="day", y="count",
        title="📅 Accidents par Jour de la Semaine",
        labels={"day": "Day", "count": "Accidents"},
        color="count",
        color_continuous_scale=["#27AE60", "#F39C12", "#E74C3C"],
    )
    fig.update_layout(template="plotly_dark", paper_bgcolor="#1B2A4A",
                      plot_bgcolor="#1B2A4A", font=dict(color="white"))
    _save_chart(fig, "accidents_by_day")
    return fig


# ================================================================
# 3. ACCIDENTS BY MONTH
# ================================================================

def chart_accidents_by_month(df: pd.DataFrame):
    """Line chart of accident trends across months."""
    monthly = df.groupby("month").size().reset_index(name="count")
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                   "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    monthly["month_name"] = monthly["month"].apply(lambda m: month_names[m - 1])

    fig = px.line(
        monthly, x="month_name", y="count",
        title="📈 Tendance Mensuelle des Accidents",
        labels={"month_name": "Month", "count": "Accidents"},
        markers=True,
    )
    fig.update_traces(line=dict(color="#E74C3C", width=3),
                      marker=dict(size=10, color="#F39C12"))
    fig.update_layout(template="plotly_dark", paper_bgcolor="#1B2A4A",
                      plot_bgcolor="#1B2A4A", font=dict(color="white"))
    _save_chart(fig, "accidents_by_month")
    return fig


# ================================================================
# 4. ACCIDENTS BY REGION
# ================================================================

def chart_accidents_by_region(df: pd.DataFrame):
    """Horizontal bar chart of accidents per region."""
    regional = df["region"].value_counts().sort_values().reset_index()
    regional.columns = ["region", "count"]

    fig = px.bar(
        regional, x="count", y="region", orientation="h",
        title="🗺️ Accidents par Région / الحوادث حسب الجهة",
        labels={"region": "Region", "count": "Accidents"},
        color="count",
        color_continuous_scale=["#2980B9", "#C0392B"],
    )
    fig.update_layout(template="plotly_dark", paper_bgcolor="#1B2A4A",
                      plot_bgcolor="#1B2A4A", font=dict(color="white"),
                      height=500)
    _save_chart(fig, "accidents_by_region")
    return fig


# ================================================================
# 5. SEVERITY DISTRIBUTION (PIE)
# ================================================================

def chart_severity_distribution(df: pd.DataFrame):
    """Pie chart of accident severity distribution."""
    sev = df["severity"].map({1: "Light", 2: "Serious", 3: "Fatal"})
    sev_counts = sev.value_counts().reset_index()
    sev_counts.columns = ["severity", "count"]

    fig = px.pie(
        sev_counts, values="count", names="severity",
        title="⚠️ Répartition de la Gravité des Accidents",
        color="severity",
        color_discrete_map={"Light": "#27AE60", "Serious": "#F39C12", "Fatal": "#E74C3C"},
        hole=0.4,
    )
    fig.update_layout(template="plotly_dark", paper_bgcolor="#1B2A4A",
                      font=dict(color="white"))
    _save_chart(fig, "severity_distribution")
    return fig


# ================================================================
# 6. ACCIDENT CAUSES (TREEMAP)
# ================================================================

def chart_accident_causes(df: pd.DataFrame):
    """Treemap of accident causes."""
    causes = df["accident_cause"].value_counts().reset_index()
    causes.columns = ["cause", "count"]

    fig = px.treemap(
        causes, path=["cause"], values="count",
        title="🔍 Causes des Accidents / أسباب الحوادث",
        color="count",
        color_continuous_scale=["#2980B9", "#E74C3C"],
    )
    fig.update_layout(template="plotly_dark", paper_bgcolor="#1B2A4A",
                      font=dict(color="white"))
    _save_chart(fig, "accident_causes_treemap")
    return fig


# ================================================================
# 7. AGE VS SEVERITY (BOX PLOT)
# ================================================================

def chart_age_vs_severity(df: pd.DataFrame):
    """Box plot of driver age distribution per severity level."""
    df_plot = df.copy()
    df_plot["severity_label"] = df_plot["severity"].map(
        {1: "Light", 2: "Serious", 3: "Fatal"}
    )

    fig = px.box(
        df_plot, x="severity_label", y="driver_age",
        title="👤 Âge du Conducteur vs Gravité",
        labels={"severity_label": "Severity", "driver_age": "Driver Age"},
        color="severity_label",
        color_discrete_map={"Light": "#27AE60", "Serious": "#F39C12", "Fatal": "#E74C3C"},
    )
    fig.update_layout(template="plotly_dark", paper_bgcolor="#1B2A4A",
                      plot_bgcolor="#1B2A4A", font=dict(color="white"))
    _save_chart(fig, "age_vs_severity")
    return fig


# ================================================================
# 8. WEATHER VS ACCIDENTS
# ================================================================

def chart_weather_vs_accidents(df: pd.DataFrame):
    """Grouped bar chart of accidents per weather condition and severity."""
    df_plot = df.copy()
    df_plot["severity_label"] = df_plot["severity"].map(
        {1: "Light", 2: "Serious", 3: "Fatal"}
    )
    weather_sev = df_plot.groupby(["weather_condition", "severity_label"]).size().reset_index(name="count")

    fig = px.bar(
        weather_sev, x="weather_condition", y="count", color="severity_label",
        title="🌦️ Conditions Météo vs Accidents",
        labels={"weather_condition": "Weather", "count": "Accidents",
                "severity_label": "Severity"},
        barmode="group",
        color_discrete_map={"Light": "#27AE60", "Serious": "#F39C12", "Fatal": "#E74C3C"},
    )
    fig.update_layout(template="plotly_dark", paper_bgcolor="#1B2A4A",
                      plot_bgcolor="#1B2A4A", font=dict(color="white"))
    _save_chart(fig, "weather_vs_accidents")
    return fig


# ================================================================
# 9. YEAR-OVER-YEAR TREND
# ================================================================

def chart_yearly_trend(df: pd.DataFrame):
    """Line chart of accident count per year with severity breakdown."""
    df_plot = df.copy()
    df_plot["severity_label"] = df_plot["severity"].map(
        {1: "Light", 2: "Serious", 3: "Fatal"}
    )
    yearly = df_plot.groupby(["year", "severity_label"]).size().reset_index(name="count")

    fig = px.line(
        yearly, x="year", y="count", color="severity_label",
        title="📊 Évolution Annuelle des Accidents",
        labels={"year": "Year", "count": "Accidents", "severity_label": "Severity"},
        markers=True,
        color_discrete_map={"Light": "#27AE60", "Serious": "#F39C12", "Fatal": "#E74C3C"},
    )
    fig.update_layout(template="plotly_dark", paper_bgcolor="#1B2A4A",
                      plot_bgcolor="#1B2A4A", font=dict(color="white"))
    _save_chart(fig, "yearly_trend")
    return fig


# ================================================================
# 10. FEATURE IMPORTANCE
# ================================================================

def chart_feature_importance(importance_dict: dict):
    """Bar chart of ML feature importance."""
    if not importance_dict:
        print("[Charts] No feature importance data")
        return

    sorted_imp = sorted(importance_dict.items(), key=lambda x: x[1], reverse=True)[:15]
    features, values = zip(*sorted_imp)

    fig = go.Figure(go.Bar(
        x=list(values),
        y=[f.replace("_", " ").title() for f in features],
        orientation="h",
        marker=dict(color=list(values),
                    colorscale=["#2980B9", "#E74C3C"]),
    ))
    fig.update_layout(
        title="🎯 Importance des Caractéristiques (Random Forest)",
        template="plotly_dark",
        paper_bgcolor="#1B2A4A",
        plot_bgcolor="#1B2A4A",
        font=dict(color="white"),
        yaxis=dict(autorange="reversed"),
        height=500,
    )
    _save_chart(fig, "feature_importance_plotly")
    return fig


# ================================================================
# GENERATE ALL CHARTS
# ================================================================

def generate_all_charts(df: pd.DataFrame, feature_importance: dict = None):
    """Generate all 10 charts from the dataset."""
    print(f"\n{'=' * 60}")
    print(f"  GENERATING ALL CHARTS")
    print(f"{'=' * 60}")

    chart_accidents_by_hour(df)
    chart_accidents_by_day(df)
    chart_accidents_by_month(df)
    chart_accidents_by_region(df)
    chart_severity_distribution(df)
    chart_accident_causes(df)
    chart_age_vs_severity(df)
    chart_weather_vs_accidents(df)
    chart_yearly_trend(df)

    if feature_importance:
        chart_feature_importance(feature_importance)

    print(f"\n[Charts] All charts saved to {SAVE_DIR}")


# ================================================================
# CLI ENTRY POINT
# ================================================================

if __name__ == "__main__":
    filepath = config.PROCESSED_DATA_DIR / "accidents_morocco_processed.csv"
    if filepath.exists():
        df = pd.read_csv(filepath, parse_dates=["date"])
        generate_all_charts(df)
    else:
        print(f"[Charts] File not found: {filepath}")
        print("[Charts] Run the data pipeline first.")
