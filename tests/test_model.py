import pytest
import os
import sys

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.data_loader import generate_dummy_data
from src.predict import ModelPredictor
from src.train import train_model

@pytest.fixture(scope="module")
def setup_model():
    """Fixture to ensure model is trained before prediction tests."""
    train_model(output_dir="test_models")
    model_path = os.path.join("test_models", "fraud_model.joblib")
    yield model_path
    # Cleanup
    if os.path.exists(model_path):
        os.remove(model_path)

def test_data_generation():
    df = generate_dummy_data(n_samples=100)
    assert len(df) == 100
    assert 'is_fraud' in df.columns
    assert set(df['is_fraud'].unique()).issubset({0, 1})

def test_predictor_success(setup_model):
    model_path = setup_model
    predictor = ModelPredictor(model_path)
    
    # Valid features
    test_features = [6.21, 2.0, 1.0, 1.7]
    result = predictor.predict(test_features)
    
    assert "is_fraud" in result
    assert "confidence" in result
    assert isinstance(result["is_fraud"], bool)

def test_predictor_invalid_input(setup_model):
    model_path = setup_model
    predictor = ModelPredictor(model_path)
    
    # Invalid features (wrong length)
    test_features = [6.21, 2.0]
    result = predictor.predict(test_features)
    
    assert "error" in result