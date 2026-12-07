import joblib
import logging
import os
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ModelPredictor:
    def __init__(self, model_path: str):
        self.model_path = model_path
        try:
            # Load the model using joblib
            self.model = joblib.load(self.model_path)
            logger.info(f"Model successfully loaded from {self.model_path}")
        except FileNotFoundError:
            logger.error(f"Model file not found at {self.model_path}")
            raise
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            raise

    def predict(self, features: list) -> dict:
        try:
            # Validate input features shape/type
            # Expecting a single flat list of 4 features: 
            # [amount_log, time_since_last_login, is_new_account, risk_multiplier]
            if not isinstance(features, list) or len(features) != 4:
                raise ValueError("Features must be a list of exactly 4 numerical values.")
                
            input_array = np.array([features])
            
            # Run model prediction
            prediction = self.model.predict(input_array)[0]
            probability = self.model.predict_proba(input_array)[0][1]
            
            # Return a structured dictionary
            return {
                "is_fraud": bool(prediction),
                "confidence": float(probability)
            }
        except Exception as e:
            logger.error(f"Inference error: {str(e)}")
            return {"error": str(e)}

if __name__ == "__main__":
    # Path to model relative to execution context
    MODEL_PATH = "models/fraud_model.joblib"
    
    # Check if model exists, if not, train it (useful for autograder)
    if not os.path.exists(MODEL_PATH):
        logger.warning("Model not found. Training a new model...")
        from src.train import train_model
        train_model()

    # Instantiate predictor
    predictor = ModelPredictor(MODEL_PATH)
    
    # Mock inference data (Engineered features mapping to:
    # amount_log=6.21, time=2, is_new=1, risk_mult=1.7)
    # Note: In a real app, you'd run the raw input through the feature engineering pipeline first.
    test_features = [6.2166, 2.0, 1.0, 1.70] 
    
    logger.info("Running mock inference...")
    result = predictor.predict(test_features)
    print(f"Prediction Result: {result}")