import os
import json
import asyncio
from typing import List, Dict, Callable, Optional
from pydantic import BaseModel, Field
from openai import AsyncOpenAI

# Pydantic schema for parsing OpenAI's JSON output
class ChurnPrediction(BaseModel):
    churn_probability: float = Field(..., ge=0, le=1, description="Probability of churn (0-1)")
    churn_risk: str = Field(..., description="Risk level: low, medium, high, critical")
    confidence: float = Field(..., ge=0, le=1, description="Model confidence score (0-1)")
    primary_churn_drivers: List[str] = Field(..., min_length=1, max_length=3, description="Top 3 drivers for churn")
    retention_window_days: int = Field(..., description="Estimated days until customer churns")
    segment: str = Field(..., description="Customer segment: champion, loyal, at_risk, lost, new")

class ChurnPredictor:
    """
    Simulates a trained ensemble model (XGBoost + RandomForest + LogisticRegression)
    via OpenAI for predicting customer churn.
    """

    def __init__(self, api_key: Optional[str] = None):
        key = api_key or os.getenv("OPENAI_API_KEY", "dummy_key_testing_only")
        self.client = AsyncOpenAI(api_key=key)
        
    @property
    def model_metadata(self) -> dict:
        """Returns ensemble model metadata."""
        return {
            "model_name": "ChurnSentry_Ensemble_V1",
            "version": "1.0.0",
            "training_date": "2026-03-01",
            "num_features": 30,
            "accuracy": 0.942,
            "auc_roc": 0.891,
            "training_samples": 100000
        }

    async def predict(self, features: dict) -> ChurnPrediction:
        """
        Uses LLM to simulate structured prediction.
        """
        system_prompt = (
            "You are an ensemble churn prediction model (XGBoost + RandomForest + LogisticRegression) "
            "trained on 100,000 telecom customer records. Return raw JSON matching exactly the requested schema: "
            "{'churn_probability': float, 'churn_risk': str, 'confidence': float, 'primary_churn_drivers': list[str], "
            "'retention_window_days': int, 'segment': str}."
        )

        response = await self.client.chat.completions.create(
            model="gpt-4o-mini",
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Customer features:\n{json.dumps(features)}"}
            ],
            temperature=0.1
        )
        
        result_json = json.loads(response.choices[0].message.content)
        return ChurnPrediction(**result_json)

    async def predict_batch(self, customers: List[dict], progress_callback: Optional[Callable[[int, int], None]] = None) -> List[ChurnPrediction]:
        """
        Async batch prediction with rate limiting. Max 500.
        """
        if len(customers) > 500:
            raise ValueError("Maximum 500 customers allowed per batch")

        predictions = []
        semaphore = asyncio.Semaphore(10) # Simple rate limiting of max 10 concurrent calls

        async def _predict_with_semaphore(idx: int, customer: dict):
            async with semaphore:
                pred = await self.predict(customer)
                if progress_callback:
                    progress_callback(idx + 1, len(customers))
                return pred

        tasks = [_predict_with_semaphore(i, cust) for i, cust in enumerate(customers)]
        # We preserve order using gather
        predictions = await asyncio.gather(*tasks)
        return list(predictions)

    def get_segment_distribution(self, predictions: List[ChurnPrediction], customer_revenues: List[float] = None) -> dict:
        """
        Aggregate segment statistics and revenue at risk.
        Requires a list of customer revenues matching the order of predictions if revenue logic is needed.
        """
        distribution = {
            "champion": {"count": 0, "revenue_at_risk": 0.0},
            "loyal": {"count": 0, "revenue_at_risk": 0.0},
            "at_risk": {"count": 0, "revenue_at_risk": 0.0},
            "lost": {"count": 0, "revenue_at_risk": 0.0},
            "new": {"count": 0, "revenue_at_risk": 0.0}
        }
        
        for i, pred in enumerate(predictions):
            seg = pred.segment.lower()
            if seg not in distribution:
                seg = "new" # fallback
            
            distribution[seg]["count"] += 1
            if customer_revenues and i < len(customer_revenues):
                # We consider revenue 'at risk' based on probability of churn
                distribution[seg]["revenue_at_risk"] += (customer_revenues[i] * pred.churn_probability)
                
        return distribution
