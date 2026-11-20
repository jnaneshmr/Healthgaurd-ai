import os
import pandas as pd
import requests
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def ensure_dirs():
    os.makedirs("data/raw/cardio", exist_ok=True)
    os.makedirs("data/raw/diabetes", exist_ok=True)

def download_uci_heart_disease_sites():
    """
    UCI ID 45 might only return Cleveland.
    The other 3 sites are often available as separate files.
    """
    sites = {
        "cleveland": "https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/processed.cleveland.data",
        "hungarian": "https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/processed.hungarian.data",
        "switzerland": "https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/processed.switzerland.data",
        "va": "https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/processed.va.data"
    }

    columns = [
        "age", "sex", "cp", "trestbps", "chol", "fbs", "restecg",
        "thalach", "exang", "oldpeak", "slope", "ca", "thal", "target"
    ]

    all_data = []

    for site, url in sites.items():
        logger.info(f"Downloading UCI Heart Disease - {site} site...")
        try:
            response = requests.get(url)
            if response.status_code == 200:
                # The .data files are comma separated but some have '?' for missing values
                # and might have trailing whitespace or different line endings
                lines = response.text.strip().split('\n')
                data = [line.strip().split(',') for line in lines if line.strip()]
                df = pd.DataFrame(data, columns=columns)
                df['site'] = site
                all_data.append(df)
                logger.info(f"Successfully downloaded {site} site. Rows: {len(df)}")
            else:
                logger.error(f"Failed to download {site} site. Status code: {response.status_code}")
        except Exception as e:
            logger.error(f"Error downloading {site} site: {e}")

    if all_data:
        full_df = pd.concat(all_data, ignore_index=True)
        full_df.to_csv("data/raw/cardio/uci_heart_disease_combined.csv", index=False)
        logger.info(f"Saved combined UCI Heart Disease to data/raw/cardio/uci_heart_disease_combined.csv. Total rows: {len(full_df)}")
    else:
        logger.error("No UCI Heart Disease data was downloaded.")

def download_cdc_diabetes():
    from ucimlrepo import fetch_ucirepo
    logger.info("Downloading CDC Diabetes Health Indicators dataset...")
    try:
        # UCI ID 891: CDC Diabetes Health Indicators
        cdc_diabetes = fetch_ucirepo(id=891)
        X = cdc_diabetes.data.features
        y = cdc_diabetes.data.targets
        df = pd.concat([X, y], axis=1)
        df.to_csv("data/raw/diabetes/cdc_diabetes_raw.csv", index=False)
        logger.info(f"Saved CDC Diabetes to data/raw/diabetes/cdc_diabetes_raw.csv. Shape: {df.shape}")
    except Exception as e:
        logger.error(f"Error downloading CDC Diabetes: {e}")

if __name__ == "__main__":
    ensure_dirs()
    download_uci_heart_disease_sites()
    download_cdc_diabetes()

    print("\n--- Manual Download Requirements ---")
    print("1. Framingham Dataset: Download 'framingham.csv' from https://www.kaggle.com/datasets/amanajmera1/framingham-heart-study-dataset")
    print("   Place it at: data/raw/cardio/framingham.csv")
    print("\n2. Pima Indians Diabetes: Download 'diabetes.csv' from https://www.kaggle.com/datasets/uciml/pima-indians-diabetes-database")
    print("   Place it at: data/raw/diabetes/pima_indians.csv")
