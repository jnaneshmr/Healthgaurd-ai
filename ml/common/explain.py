import shap
import lime
import lime.lime_tabular
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os
import json
from scipy.stats import spearmanr

def explain_model(model_pipeline, X_train, X_test, feature_names, output_dir, name):
    os.makedirs(output_dir, exist_ok=True)

    # Extract the underlying model and preprocessor
    preprocessor = model_pipeline.named_steps['preprocessor']
    model = model_pipeline.named_steps['model']

    # Process data for explainers
    X_train_proc = preprocessor.transform(X_train)
    X_test_proc = preprocessor.transform(X_test)

    # 1. SHAP
    try:
        # Use KernelExplainer for all models
        background = shap.kmeans(X_train_proc, 10)
        explainer = shap.KernelExplainer(model.predict_proba, background)
        # Reduce samples to speed up and avoid shape mismatches
        sample_size = min(20, X_test_proc.shape[0])
        shap_values = explainer.shap_values(X_test_proc[:sample_size])

        # Summary Plot (Index 1 is for "Risk" class)
        plt.figure()
        shap.summary_plot(shap_values[1], X_test_proc[:sample_size], feature_names=feature_names, show=False)
        plt.savefig(os.path.join(output_dir, f"{name}_shap_summary.png"))
        plt.close()
    except Exception as e:
        print(f"SHAP KernelExplainer failed for {name}: {e}")

    # 2. LIME
    # Pass empty list for categorical_features and specify the number of features
    lime_explainer = lime.lime_tabular.LimeTabularExplainer(
        training_data=X_train_proc,
        feature_names=feature_names,
        class_names=['No Risk', 'Risk'],
        mode='classification',
        discretize_continuous=True
    )

    # 3. Agreement
    overlap_list = []
    for i in range(sample_size):
        # SHAP top 5 indices
        shap_vals_i = np.abs(shap_values[1][i])
        shap_top5 = np.argsort(shap_vals_i)[-5:]

        # LIME top 5
        exp = lime_explainer.explain_instance(X_test_proc[i], model.predict_proba)
        lime_top_features = [exp.as_list()[j][0] for j in range(min(5, len(exp.as_list())))]

        # Convert LIME feature names back to indices for comparison
        lime_indices = []
        for f in lime_top_features:
            for idx, fname in enumerate(feature_names):
                if fname in f:
                    lime_indices.append(idx)
                    break

        overlap = len(set(shap_top5).intersection(lime_indices))
        overlap_list.append(overlap)

    agreement_results = {"avg_top5_overlap": float(np.mean(overlap_list))}
    with open(os.path.join(output_dir, f"{name}_agreement.json"), 'w') as f:
        json.dump(agreement_results, f, indent=4)

    print(f"Explainability metrics for {name} saved.")
