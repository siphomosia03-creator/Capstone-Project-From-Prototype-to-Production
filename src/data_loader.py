import pandas as pd
import numpy as np
import logging

logger = logging.getLogger(__name__)

def generate_dummy_data(n_samples: int = 10000) -> pd.DataFrame:
    """Generates synthetic data mimicking the notebook logic."""
    logger.info("Generating dummy data...")
    np.random.seed(42)
    
    data = {
        'transaction_amount': np.random.exponential(scale=100, size=n_samples),
        'time_since_last_login': np.random.randint(0, 30, size=n_samples),
        'is_new_account': np.random.choice([0, 1], size=n_samples, p=[0.8, 0.2]),
        'device_risk_score': np.random.uniform(0, 1, size=n_samples)
    }
    
    df = pd.DataFrame(data)
    
    # Inject synthetic fraud logic from notebook
    df['is_fraud'] = (
        (df['transaction_amount'] > 200) & 
        (df['is_new_account'] == 1) & 
        (df['device_risk_score'] > 0.7)
    ).astype(int)
    
    return df

def load_and_preprocess_data() -> tuple:
    """Loads data, engineers features, and returns X, y."""
    df = generate_dummy_data()
    
    logger.info("Engineering features...")
    df['amount_log'] = np.log1p(df['transaction_amount'])
    df['risk_multiplier'] = df['device_risk_score'] * df['time_since_last_login']
    
    # Drop original columns as per notebook
    df = df.drop(columns=['transaction_amount', 'device_risk_score'])
    
    X = df.drop(columns=['is_fraud'])
    y = df['is_fraud']
    
    return X, y