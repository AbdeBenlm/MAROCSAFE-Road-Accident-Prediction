"""
Model Evaluator - Moroccan Road Accident Prevention System
===========================================================
Generates evaluation charts, confusion matrices, ROC curves,
and model comparison reports for all trained classifiers.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (confusion_matrix, ConfusionMatrixDisplay,
                             roc_curve, auc, classification_report)
from sklearn.preprocessing import label_binarize
import joblib

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
import config


def plot_confusion_matrices(severity_models: dict, save_dir: Path = None):
    """Plot confusion matrices for all severity models side by side."""
    if save_dir is None:
        save_dir = config.CHARTS_DIR
    save_dir.mkdir(parents=True, exist_ok=True)

    test_data = severity_models.get("_test_data", {})
    y_test = test_data.get("y_test")
    if y_test is None:
        print("[Evaluator] No test data found")
        return

    model_names = [k for k in severity_models if not k.startswith("_")]
    fig, axes = plt.subplots(1, len(model_names), figsize=(6 * len(model_names), 5))
    if len(model_names) == 1:
        axes = [axes]

    severity_labels = ["Light (1)", "Serious (2)", "Fatal (3)"]

    for ax, name in zip(axes, model_names):
        y_pred = severity_models[name]["predictions"]
        cm = confusion_matrix(y_test, y_pred)
        sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=ax,
                    xticklabels=severity_labels, yticklabels=severity_labels)
        acc = severity_models[name]["metrics"]["accuracy"]
        ax.set_title(f"{name.replace('_', ' ').title()}\nAccuracy: {acc:.4f}", fontsize=12)
        ax.set_ylabel("Actual")
        ax.set_xlabel("Predicted")

    plt.tight_layout()
    path = save_dir / "confusion_matrices.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[Evaluator] Confusion matrices saved -> {path}")


def plot_roc_curves(severity_models: dict, save_dir: Path = None):
    """Plot ROC-AUC curves for all severity models."""
    if save_dir is None:
        save_dir = config.CHARTS_DIR
    save_dir.mkdir(parents=True, exist_ok=True)

    test_data = severity_models.get("_test_data", {})
    X_test = test_data.get("X_test")
    y_test = test_data.get("y_test")
    if y_test is None:
        return

    classes = sorted(y_test.unique())
    y_bin = label_binarize(y_test, classes=classes)
    severity_labels = {1: "Light", 2: "Serious", 3: "Fatal"}

    fig, axes = plt.subplots(1, len(classes), figsize=(6 * len(classes), 5))
    colors = ["#27AE60", "#F39C12", "#E74C3C"]

    for idx, (cls, ax) in enumerate(zip(classes, axes)):
        ax.plot([0, 1], [0, 1], "k--", alpha=0.3)
        for name in [k for k in severity_models if not k.startswith("_")]:
            model = severity_models[name]["model"]
            if hasattr(model, "predict_proba"):
                y_prob = model.predict_proba(X_test)[:, idx]
                fpr, tpr, _ = roc_curve(y_bin[:, idx], y_prob)
                roc_auc = auc(fpr, tpr)
                ax.plot(fpr, tpr, label=f"{name} (AUC={roc_auc:.3f})")
        ax.set_title(f"ROC - {severity_labels.get(cls, cls)} Severity")
        ax.set_xlabel("False Positive Rate")
        ax.set_ylabel("True Positive Rate")
        ax.legend(fontsize=8)
        ax.grid(alpha=0.3)

    plt.tight_layout()
    path = save_dir / "roc_curves.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[Evaluator] ROC curves saved -> {path}")


def plot_feature_importance(severity_models: dict, top_n: int = 15,
                            save_dir: Path = None):
    """Plot feature importance from Random Forest model."""
    if save_dir is None:
        save_dir = config.CHARTS_DIR
    save_dir.mkdir(parents=True, exist_ok=True)

    rf_data = severity_models.get("random_forest")
    if rf_data is None:
        return

    importance = rf_data["metrics"].get("feature_importance", {})
    if not importance:
        return

    # Sort by importance
    sorted_imp = sorted(importance.items(), key=lambda x: x[1], reverse=True)[:top_n]
    features, values = zip(*sorted_imp)

    fig, ax = plt.subplots(figsize=(10, 6))
    colors = plt.cm.RdYlGn_r(np.linspace(0.2, 0.8, len(features)))
    bars = ax.barh(range(len(features)), values, color=colors)
    ax.set_yticks(range(len(features)))
    ax.set_yticklabels([f.replace("_", " ").title() for f in features])
    ax.invert_yaxis()
    ax.set_xlabel("Importance")
    ax.set_title("Top Feature Importance (Random Forest)", fontsize=14)
    ax.grid(axis="x", alpha=0.3)

    # Add value labels
    for bar, val in zip(bars, values):
        ax.text(bar.get_width() + 0.002, bar.get_y() + bar.get_height() / 2,
                f"{val:.4f}", va="center", fontsize=9)

    plt.tight_layout()
    path = save_dir / "feature_importance.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[Evaluator] Feature importance saved -> {path}")


def plot_model_comparison(severity_models: dict, save_dir: Path = None):
    """Bar chart comparing all model metrics side by side."""
    if save_dir is None:
        save_dir = config.CHARTS_DIR
    save_dir.mkdir(parents=True, exist_ok=True)

    model_names = [k for k in severity_models if not k.startswith("_")]
    metrics_to_plot = ["accuracy", "precision", "recall", "f1_score"]

    data = []
    for name in model_names:
        m = severity_models[name]["metrics"]
        for metric in metrics_to_plot:
            data.append({
                "Model": name.replace("_", " ").title(),
                "Metric": metric.replace("_", " ").title(),
                "Value": m.get(metric, 0),
            })

    df_plot = pd.DataFrame(data)

    fig, ax = plt.subplots(figsize=(12, 6))
    x = np.arange(len(metrics_to_plot))
    width = 0.25
    colors = ["#2980B9", "#E74C3C", "#27AE60"]

    for i, name in enumerate(model_names):
        vals = [severity_models[name]["metrics"].get(m, 0) for m in metrics_to_plot]
        bars = ax.bar(x + i * width, vals, width, label=name.replace("_", " ").title(),
                      color=colors[i % len(colors)])
        for bar, val in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.005,
                    f"{val:.3f}", ha="center", fontsize=8)

    ax.set_xticks(x + width)
    ax.set_xticklabels([m.replace("_", " ").title() for m in metrics_to_plot])
    ax.set_ylim(0, 1.1)
    ax.set_ylabel("Score")
    ax.set_title("Model Performance Comparison", fontsize=14)
    ax.legend()
    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    path = save_dir / "model_comparison.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[Evaluator] Model comparison saved -> {path}")


def generate_full_report(severity_models: dict, save_dir: Path = None):
    """Generate all evaluation plots and a text summary."""
    if save_dir is None:
        save_dir = config.CHARTS_DIR

    plot_confusion_matrices(severity_models, save_dir)
    plot_roc_curves(severity_models, save_dir)
    plot_feature_importance(severity_models, save_dir=save_dir)
    plot_model_comparison(severity_models, save_dir)

    # Text summary
    print(f"\n{'=' * 60}")
    print(f"  MODEL EVALUATION SUMMARY")
    print(f"{'=' * 60}")
    for name in [k for k in severity_models if not k.startswith("_")]:
        m = severity_models[name]["metrics"]
        print(f"\n  {name.upper()}")
        print(f"  {'─' * 40}")
        for metric in ["accuracy", "precision", "recall", "f1_score", "roc_auc", "cv_f1_mean"]:
            val = m.get(metric)
            if val is not None:
                print(f"    {metric:18s}: {val:.4f}")
