"""
Threshold tuning utilities.
"""
from sklearn.metrics import precision_recall_curve
import numpy as np

class ThresholdOptimizer:
    """Optimizes classification thresholds."""

    @staticmethod
    def optimize_f1(y_true: np.ndarray, y_proba: np.ndarray) -> float:
        """Find the threshold that maximizes the F1 score."""
        precisions, recalls, thresholds = precision_recall_curve(y_true, y_proba)
        f1_scores = 2 * (precisions * recalls) / (precisions + recalls + 1e-9)
        best_idx = np.argmax(f1_scores)
        return thresholds[best_idx]
