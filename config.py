"""
Configuration for Bengaluru House Price Prediction Project
"""

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / 'data'
RAW_DATA_DIR = DATA_DIR / 'raw'
PROCESSED_DATA_DIR = DATA_DIR / 'processed'
MODELS_DIR = PROJECT_ROOT / 'models'

for d in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, MODELS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

MODEL_CONFIG = {
    'random_forest': {
        'n_estimators': 150,
        'max_depth': 14,
        'min_samples_split': 4,
        'min_samples_leaf': 2,
        'random_state': 42,
        'n_jobs': -1
    }
}

DATA_CONFIG = {
    'test_size': 0.2,
    'random_state': 42
}

FLASK_CONFIG = {
    'DEBUG': os.getenv('FLASK_DEBUG', 'True').lower() == 'true',
    'HOST': os.getenv('FLASK_HOST', '0.0.0.0'),
    'PORT': int(os.getenv('FLASK_PORT', 5000))
}

MODEL_PATH = MODELS_DIR / 'bengaluru_model.joblib'
SCALER_PATH = MODELS_DIR / 'bengaluru_scaler.joblib'
METRICS_PATH = MODELS_DIR / 'bengaluru_metrics.json'
COLUMNS_PATH = MODELS_DIR / 'columns.joblib'
