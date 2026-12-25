"""
Generates human-readable explainability reports.
"""
from typing import Dict, Any

class ReportGenerator:
    """Creates a text summary of churn drivers."""
    
    def generate_summary(self, shap_summary: Dict[str, float]) -> str:
        """Generate text report from feature importances."""
        top_driver = max(shap_summary, key=shap_summary.get)
        return f"The main driver for churn is: {top_driver}."
