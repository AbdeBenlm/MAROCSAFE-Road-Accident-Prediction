"""
Interactive Map Module - Moroccan Road Accident Prevention System
==================================================================
Builds a full-featured Folium map with:
  - Accident markers color-coded by severity
  - MarkerCluster for performance
  - HeatMap overlay
  - Predicted hotspot layer
  - Layer controls and legend
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import folium
from folium.plugins import MarkerCluster, HeatMap

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
import config

SAVE_DIR = config.MAPS_DIR
MAP_CENTER = config.VIZ_CONFIG["map_center"]
MAP_ZOOM = config.VIZ_CONFIG["map_zoom"]
MAX_MARKERS = config.VIZ_CONFIG["max_map_markers"]
SEV_COLORS = {1: "green", 2: "orange", 3: "red"}
SEV_ICONS = {1: "info-sign", 2: "warning-sign", 3: "remove-sign"}


# ================================================================
# MAIN MAP BUILDER
# ================================================================

def build_interactive_map(
    df: pd.DataFrame,
    hotspot_centers: list = None,
    filename: str = "morocco_accidents_map.html",
) -> folium.Map:
    """
    Build the full interactive accident map for Morocco.

    Parameters
    ----------
    df : pd.DataFrame
        Processed accident dataset with lat/lng and severity.
    hotspot_centers : list of [lat, lng] pairs
        KMeans cluster centers to overlay as hotspots.
    filename : str
        Output HTML filename.

    Returns
    -------
    folium.Map
    """
    SAVE_DIR.mkdir(parents=True, exist_ok=True)

    # ── Base map ──
    m = folium.Map(
        location=MAP_CENTER,
        zoom_start=MAP_ZOOM,
        tiles=None,
        control_scale=True,
    )

    # ── Tile layers ──
    folium.TileLayer(
        tiles=f"https://api.mapbox.com/styles/v1/mapbox/dark-v11/tiles/{{z}}/{{x}}/{{y}}?access_token={config.MAPBOX_TOKEN}",
        attr="Mapbox",
        name="🌙 Dark Mode",
        overlay=False,
    ).add_to(m)

    folium.TileLayer(
        tiles=f"https://api.mapbox.com/styles/v1/mapbox/streets-v12/tiles/{{z}}/{{x}}/{{y}}?access_token={config.MAPBOX_TOKEN}",
        attr="Mapbox",
        name="🗺️ Streets",
        overlay=False,
    ).add_to(m)

    folium.TileLayer(
        tiles=f"https://api.mapbox.com/styles/v1/mapbox/satellite-streets-v12/tiles/{{z}}/{{x}}/{{y}}?access_token={config.MAPBOX_TOKEN}",
        attr="Mapbox",
        name="🛰️ Satellite",
        overlay=False,
    ).add_to(m)

    # ── Limit markers for performance ──
    df_map = df.sample(min(MAX_MARKERS, len(df)), random_state=42).copy()

    # ── Marker cluster layer ──
    cluster = MarkerCluster(name="📍 Accident Markers", show=True)

    for _, row in df_map.iterrows():
        sev = int(row.get("severity", 1))
        color = SEV_COLORS.get(sev, "blue")
        icon = SEV_ICONS.get(sev, "info-sign")

        popup_html = f"""
        <div style="font-family:Arial; width:250px;">
            <h4 style="color:{color}; margin:0;">
                {'⚠️' if sev == 2 else '🔴' if sev == 3 else '🟢'}
                {row.get('accident_id', 'N/A')}
            </h4>
            <hr style="margin:5px 0;">
            <b>📅 Date:</b> {row.get('date', 'N/A')}<br>
            <b>🕐 Time:</b> {row.get('time', 'N/A')}<br>
            <b>📍 Location:</b> {row.get('city', '')}, {row.get('region', '')}<br>
            <b>🛣️ Road:</b> {row.get('road_name', '')} ({row.get('road_type', '')})<br>
            <b>🌦️ Weather:</b> {row.get('weather_condition', '')}<br>
            <b>🔍 Cause:</b> {row.get('accident_cause', '')}<br>
            <hr style="margin:5px 0;">
            <b>🚗 Vehicles:</b> {row.get('num_vehicles', '')}<br>
            <b>🤕 Injured:</b> {row.get('num_injured', 0)}<br>
            <b>💀 Dead:</b> {row.get('num_dead', 0)}<br>
            <b>⚠️ Severity:</b> <span style="color:{color}; font-weight:bold;">
                {'Light' if sev == 1 else 'Serious' if sev == 2 else 'Fatal'}
            </span>
        </div>
        """

        folium.Marker(
            location=[row["latitude"], row["longitude"]],
            popup=folium.Popup(popup_html, max_width=300),
            icon=folium.Icon(color=color, icon=icon, prefix="glyphicon"),
        ).add_to(cluster)

    cluster.add_to(m)

    # ── Heatmap layer ──
    heat_data = df_map[["latitude", "longitude", "severity"]].values.tolist()
    heatmap_layer = HeatMap(
        heat_data,
        name="🔥 Heatmap Layer",
        min_opacity=0.4,
        radius=18,
        blur=15,
        gradient={0.2: "#27AE60", 0.5: "#F39C12", 0.8: "#E74C3C", 1.0: "#8B0000"},
        show=False,
    )
    heatmap_layer.add_to(m)

    # ── Hotspot overlay ──
    if hotspot_centers:
        hotspot_group = folium.FeatureGroup(name="🎯 Predicted Hotspots", show=True)
        for i, center in enumerate(hotspot_centers):
            folium.CircleMarker(
                location=center,
                radius=20,
                color="#E74C3C",
                fill=True,
                fill_color="#E74C3C",
                fill_opacity=0.3,
                popup=f"Hotspot Zone #{i + 1}",
            ).add_to(hotspot_group)
        hotspot_group.add_to(m)

    # ── Layer control ──
    folium.LayerControl(collapsed=False).add_to(m)

    # ── Legend ──
    legend_html = """
    <div style="position:fixed; bottom:30px; left:30px; z-index:1000;
         background:#1B2A4A; border:2px solid #2980B9; border-radius:10px;
         padding:15px; font-family:Arial; color:white; box-shadow:0 4px 12px rgba(0,0,0,0.4);">
        <h4 style="margin:0 0 10px 0; border-bottom:1px solid #2980B9; padding-bottom:5px;">
            🚗 Légende / المفتاح
        </h4>
        <div><span style="color:#27AE60;">●</span> Light Accident (Léger)</div>
        <div><span style="color:#F39C12;">●</span> Serious Accident (Grave)</div>
        <div><span style="color:#E74C3C;">●</span> Fatal Accident (Mortel)</div>
        <div style="margin-top:5px;"><span style="color:#E74C3C;">◎</span> Predicted Hotspot</div>
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend_html))

    # ── Save ──
    filepath = SAVE_DIR / filename
    m.save(str(filepath))
    print(f"[Maps] Interactive map saved -> {filepath}")
    return m


# ================================================================
# CLI ENTRY POINT
# ================================================================

if __name__ == "__main__":
    filepath = config.PROCESSED_DATA_DIR / "accidents_morocco_processed.csv"
    if filepath.exists():
        df = pd.read_csv(filepath, parse_dates=["date"])
        build_interactive_map(df)
    else:
        print(f"[Maps] Data not found: {filepath}")
