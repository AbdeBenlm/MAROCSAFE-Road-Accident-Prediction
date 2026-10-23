import pandas as pd
import numpy as np

csv_path = r'c:\Users\abdoa\Desktop\moroccan-accident-prevention\web\frontend\data\accidents_morocco_processed.csv'
print("Reading CSV...")
df = pd.read_csv(csv_path)

regionCenters = {
    'Casablanca-Settat': [33.5731, -7.5898],
    'Rabat-Salé-Kénitra': [34.0209, -6.8416],
    'Marrakech-Safi': [31.6295, -7.9811],
    'Fès-Meknès': [34.0333, -5.0000],
    'Tanger-Tétouan-Al Hoceïma': [35.7595, -5.8340],
    'Souss-Massa': [30.4278, -9.5981],
    'Oriental': [34.6805, -1.9076],
    'Béni Mellal-Khénifra': [32.3373, -6.3498],
    'Drâa-Tafilalet': [31.9314, -4.4244],
    'Guelmim-Oued Noun': [28.9864, -10.0573],
    'Laâyoune-Sakia El Hamra': [27.1253, -13.1625],
    'Dakhla-Oued Ed-Dahab': [23.7225, -15.9082]
}

coastalRegions = ['Casablanca-Settat', 'Rabat-Salé-Kénitra', 'Tanger-Tétouan-Al Hoceïma', 'Souss-Massa', 'Guelmim-Oued Noun', 'Laâyoune-Sakia El Hamra', 'Dakhla-Oued Ed-Dahab']

np.random.seed(42)

for region in df['region'].unique():
    if region not in regionCenters:
        continue
    mask = df['region'] == region
    n = mask.sum()
    if n == 0: continue
    
    center = regionCenters[region]
    
    # 0.3 degrees is roughly 30km
    # Use normal distribution to create a dense center and sparse edges (looks like a real city)
    radius = np.abs(np.random.normal(0, 0.15, n))
    angle = np.random.uniform(0, 2*np.pi, n)
    
    lat_scatter = radius * np.sin(angle)
    lng_scatter = radius * np.cos(angle)
    
    if region in coastalRegions:
        lng_scatter = np.abs(lng_scatter) + 0.02
        if region == 'Tanger-Tétouan-Al Hoceïma':
            lat_scatter = -np.abs(lat_scatter) - 0.02
            
    df.loc[mask, 'latitude'] = center[0] + lat_scatter
    df.loc[mask, 'longitude'] = center[1] + lng_scatter

print("Saving updated coordinates to CSV...")
df.to_csv(csv_path, index=False)
print("Done!")
