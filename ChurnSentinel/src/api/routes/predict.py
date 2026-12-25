import uuid
import logging
from datetime import datetime
from typing import Dict, Any
from fastapi import APIRouter, HTTPException, BackgroundTasks

from src.api.schemas import CustomerData, ChurnPredictionResponse, BatchCustomerData, BatchJobResponse
from src.models.predictor import ChurnPredictor
from src.interventions.recommender import InterventionRecommender
from src.interventions.cost_model import CostModel

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Predictions"])

# Initialize modules
predictor = ChurnPredictor()
recommender = InterventionRecommender()
cost_model = CostModel()

# In-memory mock DB for jobs
JOBS_STORE: Dict[str, Any] = {}

def log_to_database(customer_id: str, payload: dict):
    """Mock database logging."""
    logger.info(f"Database LOG -> Saved prediction for {customer_id}")

async def process_batch_background(job_id: str, customers: list):
    """Background task to run predictions on a batch."""
    try:
        results = []
        for cust in customers:
            # We skip the 6 month tenure check in batch to avoid failing whole batch,
            # or we could apply it. Assuming we just predict for simplicity.
            cust_dict = cust.model_dump()
            pred = await predictor.predict(cust_dict["features"])
            plan = await recommender.recommend(pred, cust_dict, cust_dict["business_type"])
            roi = cost_model.calculate_roi(plan, cust_dict["total_charges"])
            
            results.append({
                "customer_id": cust.customer_id,
                "prediction": pred.model_dump(),
                "intervention_plan": plan.model_dump(),
                "roi_estimate": roi.model_dump()
            })
            
        JOBS_STORE[job_id]["status"] = "completed"
        JOBS_STORE[job_id]["results"] = results
    except Exception as e:
        logger.error(f"Batch prediction error: {str(e)}")
        JOBS_STORE[job_id]["status"] = "failed"
        JOBS_STORE[job_id]["error"] = str(e)


@router.post("/predict/churn", response_model=ChurnPredictionResponse)
async def predict_churn(customer: CustomerData):
    """Predict churn probability + intervention plan + ROI."""
    if customer.tenure_months < 6:
        raise HTTPException(status_code=422, detail="Customer must have a minimum 6 months tenure for robust predictions.")

    cust_dict = customer.model_dump()
    features = cust_dict.get("features", {})
    
    # 1. Predict
    prediction = await predictor.predict(features)
    
    # 2. Recommend interventions
    plan = await recommender.recommend(prediction, cust_dict, customer.business_type)
    
    # 3. Calculate ROI
    roi_estimate = cost_model.calculate_roi(plan, customer.total_charges)

    # 4. Save to DB
    response_payload = {
        "customer_id": customer.customer_id,
        "prediction": prediction,
        "intervention_plan": plan,
        "roi_estimate": roi_estimate
    }
    log_to_database(customer.customer_id, response_payload)

    return response_payload

@router.post("/predict/batch", response_model=BatchJobResponse)
async def predict_batch(batch: BatchCustomerData, background_tasks: BackgroundTasks):
    """Process up to 500 customers asynchronously."""
    if len(batch.customers) > 500:
        raise HTTPException(status_code=400, detail="Maximum 500 customers allowed")
        
    job_id = str(uuid.uuid4())
    # Expiry 24h
    JOBS_STORE[job_id] = {
        "status": "processing",
        "created_at": datetime.utcnow(),
        "total": len(batch.customers),
        "results": []
    }
    
    background_tasks.add_task(process_batch_background, job_id, batch.customers)
    
    return BatchJobResponse(job_id=job_id, status="processing")

@router.get("/jobs/{job_id}")
async def get_job_status(job_id: str):
    """Retrieve async batch results."""
    if job_id not in JOBS_STORE:
        raise HTTPException(status_code=404, detail="Job not found")
        
    job = JOBS_STORE[job_id]
    
    # Check 24 hour expiry
    if (datetime.utcnow() - job["created_at"]).total_seconds() > 86400:
        del JOBS_STORE[job_id]
        raise HTTPException(status_code=404, detail="Job expired and was removed.")
        
    return {
        "job_id": job_id,
        "status": job["status"],
        "results": job.get("results"),
        "error": job.get("error")
    }
