import pandas as pd
import numpy as np
import yaml
import os
from sklearn.model_selection import train_test_split
from ml.common.preprocessing import build_preprocessor

def prepare_uci_heart_data(config_path="ml/configs/cardio.yaml"):
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)

    raw_path = "data/raw/cardio/uci_heart_disease_combined.csv"
    df = pd.read_csv(raw_path, na_values='?')

    # Binarize target: original is 0 (no disease) to 4. Risk = target > 0
    df['target'] = (df['target'] > 0).astype(int)

    # Separate by site for cross-site check later if needed
    # Clean up types
    for col in config['features']['numerical']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    return df, config

if __name__ == "__main__":
    df, config = prepare_uci_heart_data()
    print(f"UCI Heart prepared. Shape: {df.shape}")
