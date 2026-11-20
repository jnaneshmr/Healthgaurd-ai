import pandas as pd
import numpy as np
import os
import yaml
from ml.common.eda import run_eda
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_cardio_eda():
    path = "data/raw/cardio/uci_heart_disease_combined.csv"
    if not os.path.exists(path):
        logger.warning(f"File not found: {path}")
        return

    # UCI Heart disease often uses '?' for missing values
    df = pd.read_csv(path, na_values='?')

    with open("ml/configs/cardio.yaml", 'r') as f:
        config = yaml.safe_load(f)

    implausible = config['data'].get('implausible_values', {})
    stats = run_eda(df, "uci_heart", "ml/reports/eda", implausible)
    logger.info(f"Cardio EDA stats: {stats}")

def run_diabetes_eda():
    path = "data/raw/diabetes/cdc_diabetes_raw.csv"
    if not os.path.exists(path):
        logger.warning(f"File not found: {path}")
        return

    df = pd.read_csv(path)

    with open("ml/configs/diabetes.yaml", 'r') as f:
        config = yaml.safe_load(f)

    implausible = config['data'].get('implausible_values', {})
    stats = run_eda(df, "cdc_diabetes", "ml/reports/eda", implausible)
    logger.info(f"Diabetes EDA stats: {stats}")

if __name__ == "__main__":
    run_cardio_eda()
    run_diabetes_eda()
