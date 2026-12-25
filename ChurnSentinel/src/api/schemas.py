from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field

from src.models.predictor import ChurnPrediction
from src.interventions.recommender import InterventionPlan
from src.interventions.cost_model import CostModelResult

class CustomerData(BaseModel):
    customer_id: str = Field(..., description="Unique ID", json_schema_extra={"example": "CUST-10293"})
    tenure_months: int = Field(..., ge=0, description="Months with company", json_schema_extra={"example": 12})
    monthly_charges: float = Field(..., ge=0, description="Monthly recurring revenue", json_schema_extra={"example": 89.99})
    total_charges: float = Field(..., ge=0, description="LTV so far", json_schema_extra={"example": 1079.88})
    products: str = Field("interned, phone", description="Products used")
    features: Dict[str, Any] = Field(default_factory=dict, description="Additional 30 features")
    business_type: str = Field("saas", description="Business context")

class ChurnPredictionResponse(BaseModel):
    customer_id: str
    prediction: ChurnPrediction
    intervention_plan: InterventionPlan
    roi_estimate: CostModelResult

class BatchCustomerData(BaseModel):
    customers: List[CustomerData] = Field(..., max_length=500, description="Up to 500 customers")

class BatchJobResponse(BaseModel):
    job_id: str = Field(..., description="UUID for the background job")
    status: str = Field(..., description="Current status of the job")
