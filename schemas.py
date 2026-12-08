from pydantic import BaseModel, Field

class PredictionRequest(BaseModel):
    # We strictly validate that the user sends exactly 4 float features
    # based on the Phase 1 model's expected inputs
    amount_log: float = Field(..., description="Log of transaction amount", ge=0)
    time_since_last_login: float = Field(..., description="Time since last login", ge=0)
    is_new_account: int = Field(..., description="1 if new account, 0 otherwise", ge=0, le=1)
    risk_multiplier: float = Field(..., description="Device risk * time", ge=0)

class PredictionResponse(BaseModel):
    is_fraud: bool
    confidence: float