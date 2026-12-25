from pydantic import BaseModel, Field
from src.interventions.recommender import InterventionPlan

class CostModelResult(BaseModel):
    total_intervention_cost: float = Field(..., description="Sum of costs for all proposed interventions")
    expected_revenue_saved: float = Field(..., description="LTV or revenue saved adjusted by success probability")
    roi_percentage: float = Field(..., description="Return on investment percentage")
    payback_period_days: int = Field(..., description="Days to recover execution cost")
    recommendation: str = Field(..., description="Action recommendation (proceed/review/skip)")

class CostModel:
    """Calculates ROI of intervention strategies."""

    def calculate_roi(self, plan: InterventionPlan, customer_revenue: float) -> CostModelResult:
        """
        Evaluate logic of the plan cost vs the saved revenue.
        customer_revenue could be customer LTV.
        """
        total_cost = plan.total_cost
        
        # Expected saved revenue is customer revenue * success probability
        expected_saved = customer_revenue * plan.overall_success_probability
        
        # Adjust individual interventions for the response
        for iv in plan.interventions:
            iv.expected_revenue_saved = customer_revenue * iv.estimated_success_rate

        if total_cost > 0:
            roi_percentage = ((expected_saved - total_cost) / total_cost) * 100
        else:
            roi_percentage = 999.9 if expected_saved > 0 else 0.0
            
        # Simplistic payback period: assuming revenue is per month (30 days)
        # customer_revenue is assumed annualized for simplicity. 
        # Daily revenue = customer_revenue / 365
        daily_revenue = (customer_revenue / 365) if customer_revenue > 0 else 0.001
        payback_period_days = int(total_cost / daily_revenue)

        if roi_percentage > 50 and payback_period_days < 90:
            recommendation = "proceed"
        elif roi_percentage > 0:
            recommendation = "review"
        else:
            recommendation = "skip"

        return CostModelResult(
            total_intervention_cost=total_cost,
            expected_revenue_saved=expected_saved,
            roi_percentage=roi_percentage,
            payback_period_days=payback_period_days,
            recommendation=recommendation
        )
