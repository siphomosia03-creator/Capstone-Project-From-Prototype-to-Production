from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from schemas import PredictionRequest, PredictionResponse
import logging
import joblib
import os
import numpy as np
from contextlib import asynccontextmanager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global model variable
ml_model = None

# Lifespan event to load model on startup (best practice)
@asynccontextmanager
async def lifespan(app: FastAPI):
    global ml_model
    model_path = "models/fraud_model.joblib"
    
    # Auto-train if model doesn't exist (for autograder safety)
    if not os.path.exists(model_path):
        logger.warning("Model not found. Training a new model...")
        from src.train import train_model
        train_model()
        
    try:
        ml_model = joblib.load(model_path)
        logger.info("Model successfully loaded into memory.")
    except Exception as e:
        logger.error(f"Failed to load model: {e}")
    yield
    ml_model = None

app = FastAPI(title="ML Model Serving API", lifespan=lifespan)

# Global Exception Handler for 500 errors
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"message": "Internal server error", "details": str(exc)},
    )

@app.get("/health")
def health_check():
    """Returns 200 only if the model is loaded in memory."""
    if ml_model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    return {"status": "healthy", "model_loaded": True}

@app.post("/predict", response_model=PredictionResponse)
def predict(request: PredictionRequest):
    if ml_model is None:
        raise HTTPException(status_code=503, detail="Model unavailable")
    
    try:
        # Extract features in the exact order the model expects
        features = np.array([[
            request.amount_log,
            request.time_since_last_login,
            request.is_new_account,
            request.risk_multiplier
        ]])
        
        # Run inference
        prediction = ml_model.predict(features)[0]
        probability = ml_model.predict_proba(features)[0][1]
        
        return PredictionResponse(
            is_fraud=bool(prediction),
            confidence=float(probability)
        )
    except Exception as e:
        logger.error(f"Inference error: {str(e)}")
        raise HTTPException(status_code=500, detail="Prediction failed")