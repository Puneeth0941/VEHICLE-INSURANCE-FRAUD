from pydantic import BaseModel, Field
from typing import Optional

class ClaimRequest(BaseModel):
    customer_name: str = Field(..., min_length=2, max_length=100)
    vehicle_number: str = Field(..., min_length=5, max_length=20)
    policy_number: str = Field(..., min_length=5, max_length=50)
    claim_amount: float = Field(..., gt=0)
    accident_description: str = Field(..., min_length=10)
    customer_age: int = Field(..., ge=18, le=100)
    vehicle_age: int = Field(..., ge=0, le=30)
    policy_tenure_months: int = Field(..., ge=1)
    vehicle_value: float = Field(..., gt=0)
    previous_claims: int = Field(..., ge=0)
    days_after_policy: int = Field(..., ge=0)

class ClaimResponse(BaseModel):
    claim_id: str
    is_fraud: bool
    fraud_probability: float
    risk_level: str
    factors: dict
    message: str
    image_analysis: dict