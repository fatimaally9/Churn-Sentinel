import pytest
import asyncio
from unittest.mock import AsyncMock, patch
from src.models.predictor import ChurnPredictor, ChurnPrediction

@pytest.fixture
def predictor():
    # Mocking standard instantiation
    with patch("src.models.predictor.os.getenv", return_value="fake_key"):
        return ChurnPredictor()

@pytest.mark.asyncio
async def test_valid_prediction(predictor):
    mock_response = AsyncMock()
    mock_response.choices = [
        AsyncMock(message=AsyncMock(content='{"churn_probability": 0.85, "churn_risk": "critical", "confidence": 0.9, "primary_churn_drivers": ["Tenure", "Price"], "retention_window_days": 10, "segment": "at_risk"}'))
    ]
    predictor.client.chat.completions.create = AsyncMock(return_value=mock_response)
    
    result = await predictor.predict({"tenure": 10})
    assert isinstance(result, ChurnPrediction)
    assert result.churn_probability == 0.85
    assert result.churn_risk == "critical"
    assert "Tenure" in result.primary_churn_drivers

@pytest.mark.asyncio
async def test_batch_prediction_limits(predictor):
    customers = [{"id": i} for i in range(501)]
    with pytest.raises(ValueError, match="Maximum 500 customers allowed per batch"):
        await predictor.predict_batch(customers)

def test_segment_distribution(predictor):
    predictions = [
        ChurnPrediction(churn_probability=0.1, churn_risk="low", confidence=0.8, primary_churn_drivers=["A"], retention_window_days=100, segment="champion"),
        ChurnPrediction(churn_probability=0.9, churn_risk="critical", confidence=0.9, primary_churn_drivers=["B"], retention_window_days=5, segment="at_risk")
    ]
    dist = predictor.get_segment_distribution(predictions, [100.0, 500.0])
    
    assert dist["champion"]["count"] == 1
    assert dist["at_risk"]["count"] == 1
    assert dist["at_risk"]["revenue_at_risk"] == 450.0  # 500 * 0.9
    assert dist["lost"]["count"] == 0

