"""
SHAP explainer engine.
"""
from typing import Any
import pandas as pd
import shap

class ShapEngine:
    """Generates SHAP values for model predictions."""
    
    def __init__(self, model: Any):
        """Initialize the explainer."""
        self.explainer = shap.TreeExplainer(model)
        
    def explain_instance(self, instance: pd.Series) -> pd.DataFrame:
        """Return the fundamental SHAP values for an instance."""
        shap_values = self.explainer.shap_values(instance.to_frame().T)
        return pd.DataFrame({'feature': instance.index, 'shap_value': shap_values[1][0]})
