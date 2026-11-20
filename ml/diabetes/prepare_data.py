import pandas as pd
import numpy as np
import yaml
import os

def prepare_diabetes_data(config_path="ml/configs/diabetes.yaml"):
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)

    # We use CDC Diabetes Health Indicators as primary dataset due to size and robustness
    raw_path = "data/raw/diabetes/cdc_diabetes_raw.csv"
    if not os.path.exists(raw_path):
        raise FileNotFoundError(f"CDC Diabetes dataset not found at {raw_path}")

    df = pd.read_csv(raw_path)

    # Subsample if dataset is large to ensure fast training/tuning as requested
    # Let's take a stratified sample of 50,000 rows if the dataset is over 50,000 rows
    if len(df) > 50000:
        target_col = config['data']['target']
        df = df.groupby(target_col, group_keys=False).apply(
            lambda x: x.sample(min(len(x), int(50000 * len(x) / len(df))), random_state=config.get('seed', 42))
        ).reset_index(drop=True)

    return df, config

if __name__ == "__main__":
    df, config = prepare_diabetes_data()
    print(f"Diabetes prepared. Shape: {df.shape}")
