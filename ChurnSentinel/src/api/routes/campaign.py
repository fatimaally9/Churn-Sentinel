from pydantic import BaseModel, Field
from fastapi import APIRouter

router = APIRouter(tags=["Campaigns"])

class CampaignRecommendRequest(BaseModel):
    segment: str = Field(..., description="Target segment")
    budget: float = Field(..., ge=0, description="Available budget in USD")
    business_type: str = Field(..., description="Contextual business type")

class CampaignPlanResponse(BaseModel):
    plan_name: str
    target_segment: str
    expected_roi_percentage: float
    channel_allocation: dict

@router.post("/campaign/recommend", response_model=CampaignPlanResponse)
async def recommend_campaign(request: CampaignRecommendRequest):
    """
    Returns a top-level campaign plan mapping budget to channel allocations.
    """
    
    # Mocked smart logic based on inputs
    if request.budget > 1000:
        allocation = {"call": 60, "email": 20, "sms": 20}
        roi = 135.5
    else:
        allocation = {"email": 80, "sms": 20, "call": 0}
        roi = 250.0 # Better ROI on cheaper channels sometimes

    return CampaignPlanResponse(
        plan_name=f"Q3 Retention - {request.segment.capitalize()}",
        target_segment=request.segment,
        expected_roi_percentage=roi,
        channel_allocation=allocation
    )
