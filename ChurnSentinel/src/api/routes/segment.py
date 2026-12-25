from typing import List, Dict
from pydantic import BaseModel, Field
from fastapi import APIRouter, HTTPException

router = APIRouter(tags=["Segmentation"])

class SegmentActionRequest(BaseModel):
    segment_name: str = Field(..., description="Target segment")
    action: str = Field(..., description="schedule_call, send_email, flag_for_review, export_csv")

class SegmentActionResponse(BaseModel):
    status: str
    action_applied: str
    target_segment: str
    customers_affected: int

# Mock global store for customers length logic
TOTAL_DB_CUSTOMERS = 150 

@router.get("/segments")
async def get_segments():
    """
    Returns distribution of segments + revenue at risk per segment.
    """
    if TOTAL_DB_CUSTOMERS < 100:
        raise HTTPException(status_code=400, detail="Requires minimum 100 customers in database for valid clustering.")
        
    # Simulated response
    return {
        "segments": {
            "champion": {"count": 45, "revenue_at_risk": 1500.0},
            "loyal": {"count": 40, "revenue_at_risk": 3200.0},
            "at_risk": {"count": 25, "revenue_at_risk": 12400.0},
            "lost": {"count": 10, "revenue_at_risk": 400.0},
            "new": {"count": 30, "revenue_at_risk": 8000.0},
            "inactive": {"count": 0, "revenue_at_risk": 0.0}
        },
        "total_revenue_at_risk": 25500.0
    }

@router.post("/segments/action", response_model=SegmentActionResponse)
async def execute_segment_action(request: SegmentActionRequest):
    """
    Bulk apply an action to a specific segment.
    """
    allowed_actions = ["schedule_call", "send_email", "flag_for_review", "export_csv"]
    if request.action not in allowed_actions:
        raise HTTPException(status_code=400, detail=f"Action must be one of {allowed_actions}")

    return SegmentActionResponse(
        status="success",
        action_applied=request.action,
        target_segment=request.segment_name,
        customers_affected=25 # mocked
    )
