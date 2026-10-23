# %% [markdown]
# # 📍 05 — Hotspot & Spatial Analysis
# ## Moroccan Road Accident Prevention & Prediction System
# 
# This notebook focuses on spatial analytics:
# 1. Geographic clustering using DBSCAN to find "accident blackspots"
# 2. Risk zoning using KMeans
# 3. Spatial density mapping

# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import folium
from folium.plugins import HeatMap
from sklearn.cluster import DBSCAN, KMeans
from sklearn.preprocessing import StandardScaler
import sys
sys.path.insert(0, '..')
import config
from src.data.processor import load_cleaned_data

# %% [markdown]
# ## 1. Load Geographic Data

# %%
df = load_cleaned_data()
coords = df[['latitude', 'longitude']].values
print(f"Loaded {len(coords)} coordinates.")

# %% [markdown]
# ## 2. DBSCAN Clustering for High-Density Hotspots
# 
# DBSCAN is ideal for finding arbitrary shaped clusters (accident hot zones) while ignoring noise (isolated accidents).

# %%
# Convert km to radians for eps (DBSCAN haversine metric)
kms_per_radian = 6371.0088
eps_km = 2.0  # cluster radius of 2km
eps_rad = eps_km / kms_per_radian

# Only cluster severe and fatal accidents to find critical hotspots
severe_df = df[df['severity'] >= 2].copy()
severe_coords = np.radians(severe_df[['latitude', 'longitude']].values)

print(f"Clustering {len(severe_coords)} serious/fatal accidents...")

dbscan = DBSCAN(eps=eps_rad, min_samples=10, algorithm='ball_tree', metric='haversine')
severe_df['cluster'] = dbscan.fit_predict(severe_coords)

num_clusters = len(set(severe_df['cluster'])) - (1 if -1 in severe_df['cluster'] else 0)
noise_points = list(severe_df['cluster']).count(-1)

print(f"Identified {num_clusters} critical hotspots.")
print(f"Noise points (isolated accidents): {noise_points}")

# %% [markdown]
# ## 3. Visualizing Hotspots

# %%
plt.figure(figsize=(10, 8))
# Plot noise as light gray
noise_mask = severe_df['cluster'] == -1
plt.scatter(severe_df.loc[noise_mask, 'longitude'], severe_df.loc[noise_mask, 'latitude'], 
            c='lightgray', s=10, alpha=0.5, label='Noise')

# Plot clusters
cluster_mask = severe_df['cluster'] != -1
scatter = plt.scatter(severe_df.loc[cluster_mask, 'longitude'], severe_df.loc[cluster_mask, 'latitude'], 
            c=severe_df.loc[cluster_mask, 'cluster'], cmap='tab20', s=30, alpha=0.8)

plt.title('DBSCAN Spatial Hotspots (Serious & Fatal Accidents)')
plt.xlabel('Longitude')
plt.ylabel('Latitude')
plt.grid(alpha=0.3)
plt.show()

# %% [markdown]
# ## 4. KMeans Risk Zoning
# 
# Let's divide the country into 50 macro-zones and assign a risk score to each.

# %%
kmeans = KMeans(n_clusters=50, random_state=config.RANDOM_SEED, n_init=10)
df['zone'] = kmeans.fit_predict(StandardScaler().fit_transform(coords))

# Calculate risk score per zone
zone_stats = df.groupby('zone').agg(
    total_accidents=('accident_id', 'count'),
    fatalities=('num_dead', 'sum'),
    injuries=('num_injured', 'sum'),
    avg_severity=('severity', 'mean')
).reset_index()

zone_stats['risk_index'] = (
    (zone_stats['total_accidents'] * 0.2) + 
    (zone_stats['fatalities'] * 0.5) + 
    (zone_stats['injuries'] * 0.3)
)
# Normalize to 0-1
zone_stats['risk_index'] = zone_stats['risk_index'] / zone_stats['risk_index'].max()

# Merge back
df = df.merge(zone_stats[['zone', 'risk_index']], on='zone')

# %%
plt.figure(figsize=(10, 8))
scatter = plt.scatter(df['longitude'], df['latitude'], c=df['risk_index'], 
                      cmap='YlOrRd', s=10, alpha=0.6)
plt.colorbar(scatter, label='Zone Risk Index')
plt.title('KMeans Macro-Zones by Computed Risk Index')
plt.xlabel('Longitude')
plt.ylabel('Latitude')
plt.show()

# %% [markdown]
# ## 5. Interactive Folium Heatmap Generation

# %%
# Create base map centered on Morocco
m = folium.Map(location=[31.79, -7.09], zoom_start=6, tiles='CartoDB dark_matter')

# Add heatmap layer
heat_data = [[row['latitude'], row['longitude'], row['severity']] for index, row in df.iterrows()]
HeatMap(heat_data, radius=12, blur=15, max_zoom=10).add_to(m)

# Save to view externally
m.save('morocco_heatmap_preview.html')
print("Heatmap saved to 'morocco_heatmap_preview.html'")

# %% [markdown]
# ## Summary
# 
# - **DBSCAN** successfully isolates specific road segments with abnormally high fatal accident densities. These represent actionable areas for infrastructure improvement.
# - **KMeans** partitions the country into macro-zones, allowing authorities to rank regions by a composite risk index and allocate enforcement resources effectively.
