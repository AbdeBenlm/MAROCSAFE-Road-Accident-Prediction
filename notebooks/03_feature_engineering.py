# %% [markdown]
# # ⚙️ 03 — Feature Engineering
# ## Moroccan Road Accident Prevention & Prediction System
# 
# Pipeline steps:
# 1. Cyclical encoding for temporal features (hour, month, day_of_week)
# 2. Derive geographic and risk features
# 3. Categorical encoding (One-Hot / Target)
# 4. Standard Scaling
# 5. SMOTE oversampling for class imbalance (fatal vs light)

# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from imblearn.over_sampling import SMOTE
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
import sys
sys.path.insert(0, '..')
import config
from src.data.processor import (
    load_cleaned_data, encode_cyclical_features, calculate_risk_scores,
    encode_categorical_features, prepare_ml_features, apply_smote,
    process_dataset, save_processed_data
)

# %% [markdown]
# ## 1. Load Cleaned Data

# %%
df = load_cleaned_data()
print(f"Cleaned shape: {df.shape}")
df.head(3)

# %% [markdown]
# ## 2. Feature Engineering

# %%
df = encode_cyclical_features(df)
df = calculate_risk_scores(df)
df = encode_categorical_features(df)

print(f"New engineered columns added: {[c for c in df.columns if 'sin' in c or 'cos' in c or 'risk' in c]}")

# %% [markdown]
# ## 3. Prepare ML Matrix & Scale

# %%
X, y, feature_cols = prepare_ml_features(df)
print(f"Feature matrix X shape: {X.shape}")
print(f"Target vector y shape: {y.shape}")

# %% [markdown]
# ## 4. Address Class Imbalance (SMOTE)

# %%
y_counts = y.value_counts().sort_index()
print(f"Original class distribution: {y_counts.to_dict()}")

# %%
X_res, y_res = apply_smote(X, y)
y_res_counts = pd.Series(y_res).value_counts().sort_index()
print(f"SMOTE class distribution: {y_res_counts.to_dict()}")

# %%
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
y_counts.plot(kind='bar', ax=ax1, color='#2980B9')
ax1.set_title('Original Class Distribution')
y_res_counts.plot(kind='bar', ax=ax2, color='#27AE60')
ax2.set_title('After SMOTE Oversampling')
plt.tight_layout()
plt.show()

# %% [markdown]
# ## 5. PCA Visualization (Optional)

# %%
pca = PCA(n_components=2)
X_pca = pca.fit_transform(StandardScaler().fit_transform(X_res))

# Subsample for plotting speed
sample_idx = np.random.choice(len(X_pca), 5000, replace=False)
X_pca_sample = X_pca[sample_idx]
y_sample = y_res[sample_idx]

plt.figure(figsize=(8, 6))
scatter = plt.scatter(X_pca_sample[:, 0], X_pca_sample[:, 1], c=y_sample, cmap='viridis', alpha=0.5, s=10)
plt.colorbar(scatter, label='Severity (1=Light, 2=Serious, 3=Fatal)')
plt.title('PCA of Engineered Features (2D Projection)')
plt.xlabel('First Principal Component')
plt.ylabel('Second Principal Component')
plt.show()

# %% [markdown]
# ## 6. Save Processed Data

# %%
save_processed_data(df)
print(f"\nFinal processed shape: {df.shape}")
print(f"Saved {len(feature_cols)} features for model training.")

# %% [markdown]
# ## Summary
# 
# - **Cyclical encoding**: Handled discontinuity of time (e.g., 23:00 to 00:00) using sine/cosine transforms
# - **Risk scoring**: Aggregated historical risk by region, weather, and road type
# - **SMOTE**: Synthesized minority class (Fatal) to ensure balanced model training
# - **Scaling**: Standardized numeric features (fit on train set)
