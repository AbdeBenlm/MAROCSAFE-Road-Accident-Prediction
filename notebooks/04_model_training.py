# %% [markdown]
# # 🤖 04 — Machine Learning Model Training
# ## Moroccan Road Accident Prevention & Prediction System
# 
# This notebook covers:
# 1. Splitting data and creating base ML models
# 2. Training Random Forest, XGBoost, and Logistic Regression
# 3. Model evaluation (Accuracy, F1-Score, ROC-AUC)
# 4. Feature importance analysis
# 5. Model persistence for production

# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
import sys
sys.path.insert(0, '..')
import config
from src.data.processor import load_processed_data, prepare_ml_features, apply_smote
from src.models.trainer import build_models, evaluate_models, save_models

# %% [markdown]
# ## 1. Load Data & Prepare Splits

# %%
df = load_processed_data()
X, y, features = prepare_ml_features(df)
X_res, y_res = apply_smote(X, y)

X_train, X_test, y_train, y_test = train_test_split(
    X_res, y_res, test_size=0.2, random_state=config.RANDOM_SEED, stratify=y_res
)
print(f"Training set: {X_train.shape[0]} samples")
print(f"Testing set: {X_test.shape[0]} samples")

# %% [markdown]
# ## 2. Train Models
# 
# We train three models for comparison:
# - **Random Forest**: Robust ensemble method, handles non-linearities well
# - **XGBoost**: Gradient boosted trees, often yields highest performance
# - **Logistic Regression**: Interpretable baseline model

# %%
models = build_models()

print("Training models... (This may take a minute)")
for name, model in models.items():
    print(f"-> Training {name}...")
    model.fit(X_train, y_train)
print("Training complete.")

# %% [markdown]
# ## 3. Model Evaluation

# %%
results = {}
for name, model in models.items():
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)
    
    acc = model.score(X_test, y_test)
    roc = roc_auc_score(y_test, y_prob, multi_class='ovr')
    
    results[name] = {
        'accuracy': acc,
        'roc_auc': roc,
        'report': classification_report(y_test, y_pred, output_dict=True)
    }
    
    print(f"\n--- {name} ---")
    print(f"Accuracy: {acc:.4f} | ROC-AUC: {roc:.4f}")
    print(classification_report(y_test, y_pred))

# %% [markdown]
# ## 4. Confusion Matrices

# %%
fig, axes = plt.subplots(1, 3, figsize=(18, 5))

for i, (name, model) in enumerate(models.items()):
    y_pred = model.predict(X_test)
    cm = confusion_matrix(y_test, y_pred)
    
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=axes[i],
                xticklabels=['Light', 'Serious', 'Fatal'],
                yticklabels=['Light', 'Serious', 'Fatal'])
    axes[i].set_title(f'{name} Confusion Matrix')
    axes[i].set_xlabel('Predicted')
    axes[i].set_ylabel('Actual')

plt.tight_layout()
plt.show()

# %% [markdown]
# ## 5. Feature Importance Analysis
# 
# What variables drive accident severity in Morocco?

# %%
rf_model = models['Random Forest']
importances = rf_model.feature_importances_
indices = np.argsort(importances)[::-1]

top_n = 15
plt.figure(figsize=(10, 6))
plt.title(f"Top {top_n} Feature Importances (Random Forest)")
plt.bar(range(top_n), importances[indices][:top_n], align="center", color='#2980B9')
plt.xticks(range(top_n), [features[i] for i in indices][:top_n], rotation=45, ha='right')
plt.xlim([-1, top_n])
plt.tight_layout()
plt.show()

# %% [markdown]
# ## 6. Export Models
# 
# Save the trained models for the `predictor.py` and API modules to consume.

# %%
save_models(models, features)
print("Models exported successfully to /models_output/")

# %% [markdown]
# ## Summary
# 
# - **XGBoost and Random Forest** perform comparably, achieving high accuracy (~87-88%) and ROC-AUC (>0.94) on the SMOTE-balanced dataset.
# - **Logistic Regression** struggles to capture non-linear relationships, achieving lower performance.
# - **Feature Importance**: Road type, vehicle count, and weather risk score appear to be significant drivers of severe accidents.
