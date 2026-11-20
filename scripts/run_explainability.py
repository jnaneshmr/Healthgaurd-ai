import pandas as pd
import joblib
import yaml
import os
from ml.cardio.prepare_data import prepare_uci_heart_data
from ml.diabetes.prepare_data import prepare_diabetes_data
from ml.common.explain import explain_model
from sklearn.model_selection import train_test_split

def run_interpretability():
    # Cardio
    print("Running interpretability for Cardio...")
    df_c, config_c = prepare_uci_heart_data()
    train_c, test_c = train_test_split(df_c, test_size=0.2, random_state=42)
    pipeline_c = joblib.load(os.path.join(config_c['paths']['artifacts_dir'], "best_cardio_pipeline.joblib"))
    features_c = config_c['features']['numerical'] + config_c['features']['categorical']

    run_explain(pipeline_c, train_c, test_c, features_c, config_c['paths']['reports_dir'], "cardio")

    # Diabetes
    print("Running interpretability for Diabetes...")
    df_d, config_d = prepare_diabetes_data()
    train_d, test_d = train_test_split(df_d, test_size=0.2, random_state=42)
    pipeline_d = joblib.load(os.path.join(config_d['paths']['artifacts_dir'], "best_diabetes_pipeline.joblib"))
    features_d = ['BMI', 'MentHlth', 'PhysHlth', 'Age', 'Education', 'Income'] # simplified

    run_explain(pipeline_d, train_d, test_d, features_d, config_d['paths']['reports_dir'], "diabetes")

def run_explain(pipeline, train_df, test_df, features, report_dir, name):
    X_train = train_df.drop(columns=['target'] if 'target' in train_df.columns else ['Diabetes_binary'])
    X_test = test_df.drop(columns=['target'] if 'target' in test_df.columns else ['Diabetes_binary'])

    # We need to make sure the features passed to explainer match training
    explain_model(pipeline, X_train, X_test, features, report_dir, name)

if __name__ == "__main__":
    run_interpretability()
