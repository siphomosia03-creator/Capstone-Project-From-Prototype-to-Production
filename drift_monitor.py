import pandas as pd
import numpy as np
from evidently.report import Report
from evidently.metric_preset import DataDriftPreset
from alerting import send_slack_alert

def calculate_drift(reference_data: pd.DataFrame, current_data: pd.DataFrame) -> dict:
    """Calculates drift using Evidently AI."""
    print("Calculating drift...")
    
    # Initialize Evidently Report with DataDriftPreset
    report = Report(metrics=[DataDriftPreset()])
    
    # Run report calculation
    report.run(reference_data=reference_data, current_data=current_data)
    
    # Extract results as a dictionary
    results = report.as_dict()
    
    # Extract the overall drift score (share of drifted columns)
    # In Evidently, 'dataset_drift' indicates if the whole dataset drifted
    # 'share_of_drifted_columns' gives the numerical score
    drift_metrics = results['metrics'][0]['result']
    drift_score = drift_metrics.get('share_of_drifted_columns', 0.0)
    
    return {
        "drift_score": drift_score,
        "dataset_drifted": drift_metrics.get('dataset_drift', False),
        "details": drift_metrics
    }

def check_and_alert(drift_score: float, threshold: float = 0.2):
    """Checks if drift exceeds threshold and triggers alert."""
    if drift_score > threshold:
        print(f"ALERT: Drift score {drift_score:.2f} exceeds threshold {threshold}")
        send_slack_alert(
            message=f"🚨 Data Drift Alert: Score {drift_score:.2f} exceeds threshold {threshold}",
            drift_score=drift_score
        )
    else:
        print(f"System operating within normal parameters. Drift Score: {drift_score:.2f}")

if __name__ == "__main__":
    # 1. Create Mock Reference Data (e.g., Training Data)
    np.random.seed(42)
    reference_data = pd.DataFrame({
        'amount_log': np.random.normal(loc=5.0, scale=1.0, size=1000),
        'time_since_last_login': np.random.uniform(0, 30, size=1000),
        'risk_multiplier': np.random.uniform(0, 2, size=1000)
    })
    
    # 2. Create Mock Current Data (Simulating a massive shift in transaction amounts)
    # This should trigger the drift alert
    current_data = pd.DataFrame({
        'amount_log': np.random.normal(loc=8.0, scale=2.0, size=1000), # Drifted!
        'time_since_last_login': np.random.uniform(0, 30, size=1000),
        'risk_multiplier': np.random.uniform(0, 2, size=1000)
    })
    
    # 3. Run pipeline
    drift_results = calculate_drift(reference_data, current_data)
    print(f"Drift Results: {drift_results['drift_score']}")
    
    # 4. Check and Alert
    check_and_alert(drift_results['drift_score'])