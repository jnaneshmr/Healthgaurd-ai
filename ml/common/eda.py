import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
import yaml
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_config(config_path):
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

def run_eda(df, name, output_dir, implausible_values=None):
    """
    Perform EDA: shape, missingness, implausible values, class balance, and save plots.
    """
    os.makedirs(output_dir, exist_ok=True)
    logger.info(f"Running EDA for {name}...")

    stats = {
        "name": name,
        "shape": df.shape,
        "columns": df.columns.tolist(),
        "missing_values": df.isnull().sum().to_dict(),
    }

    # Treat implausible values as NaN if specified
    if implausible_values:
        for col, values in implausible_values.items():
            if col in df.columns:
                # Convert to numeric first to be safe
                df[col] = pd.to_numeric(df[col], errors='coerce')
                count = df[col].isin(values).sum()
                stats[f"implausible_{col}_count"] = int(count)
                df.loc[df[col].isin(values), col] = np.nan
                logger.info(f"Treated {count} implausible values in {col} as NaN")

    # Re-check missingness after treating implausible values
    stats["missing_values_after_implausible"] = df.isnull().sum().to_dict()

    # Plots
    sns.set_theme(style="whitegrid")

    # 1. Missingness Heatmap
    plt.figure(figsize=(12, 6))
    sns.heatmap(df.isnull(), cbar=False, cmap='viridis')
    plt.title(f'Missing Values Heatmap - {name}')
    plt.savefig(os.path.join(output_dir, f"{name}_missingness.png"))
    plt.close()

    # 2. Target Balance
    target_col = None
    # Guessing target column if not obvious
    potential_targets = ['target', 'Diabetes_binary', 'Outcome', 'TenYearCHD']
    for t in potential_targets:
        if t in df.columns:
            target_col = t
            break

    if target_col:
        plt.figure(figsize=(8, 6))
        sns.countplot(x=target_col, data=df)
        plt.title(f'Target Distribution - {name} ({target_col})')
        plt.savefig(os.path.join(output_dir, f"{name}_target_dist.png"))
        plt.close()
        stats["target_balance"] = df[target_col].value_counts().to_dict()

    # 3. Correlations
    plt.figure(figsize=(14, 10))
    # Filter to numeric columns for correlation
    numeric_df = df.select_dtypes(include=[np.number])
    if not numeric_df.empty:
        corr = numeric_df.corr()
        sns.heatmap(corr, annot=False, cmap='coolwarm')
        plt.title(f'Correlation Matrix - {name}')
        plt.savefig(os.path.join(output_dir, f"{name}_correlation.png"))
        plt.close()

    return stats

if __name__ == "__main__":
    # This can be called with specific datasets
    pass
