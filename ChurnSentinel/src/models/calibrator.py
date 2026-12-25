"""
Probability calibrator.
"""
from sklearn.calibration import CalibratedClassifierCV
from typing import Any

class Calibrator:
    """Calibrates model probabilities."""
    
    def __init__(self, base_estimator: Any):
        """Initialize with a fitted base estimator."""
        self.calibrated_model = CalibratedClassifierCV(base_estimator, method='isotonic', cv='prefit')

    def fit(self, X_val, y_val):
        """Fit the calibrator on a validation set."""
        self.calibrated_model.fit(X_val, y_val)
