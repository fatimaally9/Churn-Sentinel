import os
from typing import List
from pydantic import BaseModel, Field
from openai import AsyncOpenAI
from src.models.predictor import ChurnPrediction

class Intervention(BaseModel):
    channel: str = Field(..., description="Communication channel (call/sms/email/push)")
    timing: str = Field(..., description="When to trigger (immediate/24h/3days/1week)")
    message_template: str = Field(..., description="Personalized message template")
    estimated_success_rate: float = Field(..., description="Estimated probability of success (0-1)")
    cost_to_execute: float = Field(..., description="Estimated cost in USD")
    expected_revenue_saved: float = Field(0.0, description="Estimated revenue saved in USD")

class InterventionPlan(BaseModel):
    interventions: List[Intervention]
    business_type: str = Field(..., description="Contextual business type")
    overall_success_probability: float = Field(..., description="Overall probability of retaining customer")
    total_cost: float = Field(..., description="Total execution cost of plan")

class InterventionRecommender:
    """Generates personalized intervention strategies."""

    SUPPORTED_BUSINESS_TYPES = ["medspa", "telecom", "saas", "retail", "real_estate"]

    def __init__(self, api_key: str = None):
        key = api_key or os.getenv("OPENAI_API_KEY", "dummy_key_testing_only")
        self.client = AsyncOpenAI(api_key=key)

    async def _generate_message(self, business_type: str, tenure: int, products: str, churn_drivers: str, channel: str) -> str:
        """Uses OpenAI to generate personalized message."""
        prompt = (
            f"Write a personalised retention {channel.upper()} for a {business_type} customer who has "
            f"been with us {tenure} months, uses {products}, and shows {churn_drivers} as risk signals. "
            "Under 160 characters. Do not include placeholders, generate a realistic example."
        )

        response = await self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=60
        )
        return response.choices[0].message.content.strip()

    async def recommend(self, prediction: ChurnPrediction, customer: dict, business_type: str) -> InterventionPlan:
        """Recommends an intervention plan based on risk level."""
        if business_type not in self.SUPPORTED_BUSINESS_TYPES:
            business_type = "saas"

        tenure = customer.get("tenure_months", 0)
        products = str(customer.get("products", "our standard service"))
        drivers = ", ".join(prediction.primary_churn_drivers)

        interventions = []
        
        if prediction.churn_risk == "critical":
            msg = await self._generate_message(business_type, tenure, products, drivers, "phone script")
            interventions.append(
                Intervention(
                    channel="call", timing="immediate", message_template=msg,
                    estimated_success_rate=0.40, cost_to_execute=15.00
                )
            )
        elif prediction.churn_risk == "high":
            msg_sms = await self._generate_message(business_type, tenure, products, drivers, "sms")
            interventions.append(
                Intervention(
                    channel="sms", timing="immediate", message_template=msg_sms,
                    estimated_success_rate=0.25, cost_to_execute=0.05
                )
            )
            interventions.append(
                Intervention(
                    channel="email", timing="24h", message_template="Special offer attached to improve your experience based on recent feedback.",
                    estimated_success_rate=0.15, cost_to_execute=0.01
                )
            )
        elif prediction.churn_risk == "medium":
            msg_email = await self._generate_message(business_type, tenure, products, drivers, "email")
            interventions.append(
                Intervention(
                    channel="email", timing="3days", message_template=msg_email,
                    estimated_success_rate=0.10, cost_to_execute=0.01
                )
            )
        else: # low risk
            interventions.append(
                Intervention(
                    channel="email", timing="1week", message_template="Quarterly check-in newsletter. We hope everything is going great!",
                    estimated_success_rate=0.05, cost_to_execute=0.01
                )
            )

        total_cost = sum(iv.cost_to_execute for IV in interventions for iv in [IV])
        overall_success = max(interventions, key=lambda i: i.estimated_success_rate).estimated_success_rate if interventions else 0.0

        return InterventionPlan(
            interventions=interventions,
            business_type=business_type,
            overall_success_probability=overall_success,
            total_cost=total_cost
        )
