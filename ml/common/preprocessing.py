import pandas as pd
import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.base import BaseEstimator, TransformerMixin

class ImplausibleValueTransformer(BaseEstimator, TransformerMixin):
    """
    Treat implausible values (e.g. 0 for blood pressure, cholesterol, BMI) as NaN.
    """
    def __init__(self, implausible_map=None):
        self.implausible_map = implausible_map or {}

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        X_ = X.copy()
        for col, bad_vals in self.implausible_map.items():
            if col in X_.columns:
                X_[col] = pd.to_numeric(X_[col], errors='coerce')
                X_[col] = X_[col].apply(lambda val: np.nan if val in bad_vals else val)
        return X_

    def get_feature_names_out(self, input_features=None):
        if input_features is None:
            return np.array([], dtype=object)
        return np.asarray(input_features, dtype=object)

def build_preprocessor(numerical_features, categorical_features, implausible_map=None):
    """
    Builds a reusable sklearn ColumnTransformer pipeline for preprocessing.
    """
    # Imputation + Scaling for numerical features
    numeric_transformer = Pipeline(steps=[
        ('implausible', ImplausibleValueTransformer(implausible_map)),
        ('imputer', SimpleImputer(strategy='median')),
        ('scaler', StandardScaler())
    ])

    # Imputation + OneHotEncoding for categorical features
    categorical_transformer = Pipeline(steps=[
        ('imputer', SimpleImputer(strategy='most_frequent')),
        ('onehot', OneHotEncoder(handle_unknown='ignore', sparse_output=False))
    ])

    preprocessor = ColumnTransformer(
        transformers=[
            ('num', numeric_transformer, numerical_features),
            ('cat', categorical_transformer, categorical_features)
        ],
        remainder='drop'
    )

    return preprocessor
