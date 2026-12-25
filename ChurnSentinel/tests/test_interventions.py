import pytest
from unittest.mock import AsyncMock, patch
from src.interventions.recommender import InterventionRecommender, InterventionPlan
from src.interventions.cost_model import CostModel
from src.models.predictor import ChurnPrediction

@pytest.fixture
def recommender():
    with patch("src.interventions.recommender.os.getenv", return_value="fake_key"):
        return InterventionRecommender()

@pytest.fixture
def cost_model():
    return CostModel()

@pytest.mark.asyncio
async def test_recommender_business_type_fallbacks(recommender):
    recommender._generate_message = AsyncMock(return_value="Mocked message.")
    
    pred = ChurnPrediction(churn_probability=0.9, churn_risk="critical", confidence=0.9, primary_churn_drivers=["Price"], retention_window_days=5, segment="at_risk")
    
    # Supported type
    plan1 = await recommender.recommend(pred, {}, "medspa")
    assert plan1.business_type == "medspa"
    
    # Unsupported fallback
    plan2 = await recommender.recommend(pred, {}, "invalid_type")
    assert plan2.business_type == "saas"

@pytest.mark.asyncio
async def test_cost_model_roi(recommender, cost_model):
    recommender._generate_message = AsyncMock(return_value="Mocked message.")
    
    pred = ChurnPrediction(churn_probability=0.9, churn_risk="critical", confidence=0.9, primary_churn_drivers=["Price"], retention_window_days=5, segment="at_risk")
    plan = await recommender.recommend(pred, {"tenure_months": 5}, "saas")
    
    roi_result = cost_model.calculate_roi(plan, customer_revenue=1000.0)
    
    # Critical risk triggers a call (cost 15.0, success 0.40)
    assert roi_result.total_intervention_cost == 15.0
    assert roi_result.expected_revenue_saved == 400.0  # 1000 * 0.40
    # ROI: (400 - 15) / 15 * 100 = 385 / 15 * 100 = 2566.6%
    assert roi_result.roi_percentage > 2000.0
    assert roi_result.recommendation == "proceed"

def test_cost_model_zero_budget(cost_model):
    from src.interventions.recommender import Intervention
    
    iv = Intervention(channel="email", timing="1week", message_template="ok", estimated_success_rate=0.1, cost_to_execute=0.0, expected_revenue_saved=0.0)
    plan = InterventionPlan(interventions=[iv], business_type="saas", overall_success_probability=0.1, total_cost=0.0)
    
    res = cost_model.calculate_roi(plan, 500)
    assert res.total_intervention_cost == 0.0
    assert res.roi_percentage == 999.9  # Fallback for division by zero showing positive ROI
    assert res.recommendation == "proceed"
