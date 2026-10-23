# %% [markdown]
# # 🧹 02 — Data Cleaning & Preprocessing
# ## Moroccan Road Accident Prevention & Prediction System
#
# Pipeline steps:
# 1. Handle missing values (median/mode imputation)
# 2. Detect and flag outliers (IQR method)
# 3. Validate coordinates (Morocco bounding box)
# 4. Standardise categorical labels
# 5. Generate data quality report

# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import sys
sys.path.insert(0, '..')
import config
from src.data.cleaner import (
    load_raw_data, handle_missing_values, detect_outliers_iqr,
    validate_coordinates, standardise_labels, generate_quality_report,
    clean_dataset, save_cleaned_data
)

# %% [markdown]
# ## 1. Load Raw Data

# %%
df = load_raw_data()
print(f"Raw shape: {df.shape}")
print(f"\nMissing values:\n{df.isnull().sum()[df.isnull().sum() > 0]}")

# %% [markdown]
# ## 2. Handle Missing Values

# %%
df = handle_missing_values(df)

# %% [markdown]
# ## 3. Outlier Detection

# %%
df = detect_outliers_iqr(df)
outlier_df = df[df['is_outlier'] == True]
print(f"\nOutlier examples:")
outlier_df[['accident_id', 'severity', 'num_dead', 'num_injured', 'driver_age']].head(10)

# %%
fig, axes = plt.subplots(1, 4, figsize=(18, 4))
for ax, col in zip(axes, ['num_vehicles', 'num_injured', 'num_dead', 'driver_age']):
    sns.boxplot(data=df, y=col, ax=ax, color='#2980B9')
    ax.set_title(f'{col} Distribution')
plt.tight_layout()
plt.show()

# %% [markdown]
# ## 4. Coordinate Validation

# %%
df = validate_coordinates(df)

# %%
fig, ax = plt.subplots(figsize=(10, 8))
ax.scatter(df['longitude'], df['latitude'], s=1, alpha=0.3, color='#E74C3C')
ax.set_title('Validated Accident Coordinates (Morocco)')
ax.set_xlabel('Longitude')
ax.set_ylabel('Latitude')
ax.set_xlim(-17.5, -1)
ax.set_ylim(21, 36)
plt.grid(alpha=0.3)
plt.show()

# %% [markdown]
# ## 5. Standardise Labels

# %%
df = standardise_labels(df)
print(f"\nSeverity labels: {df['severity_label'].value_counts().to_dict()}")

# %% [markdown]
# ## 6. Data Quality Report

# %%
report = generate_quality_report(df)

# %% [markdown]
# ## 7. Save Cleaned Data

# %%
save_cleaned_data(df)
print(f"\nFinal cleaned shape: {df.shape}")
print(f"Columns: {list(df.columns)}")

# %% [markdown]
# ## Summary
# 
# - **Missing values**: All imputed (median for numeric, mode for categorical)
# - **Outliers**: Flagged using IQR but not removed (fatal accidents preserved)
# - **Coordinates**: All within Morocco bounding box
# - **Labels**: Standardised and severity_label added
# - **Data loss**: < 1% of rows dropped
