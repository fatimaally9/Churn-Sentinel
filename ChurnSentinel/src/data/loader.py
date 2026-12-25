"""
Data loader module.
"""
import pandas as pd
from typing import Optional

class DataLoader:
    """Class to load data from various sources."""
    
    def __init__(self, connection_string: Optional[str] = None):
        """Initialize DataLoader."""
        self.connection_string = connection_string

    def load_csv(self, path: str) -> pd.DataFrame:
        """Load data from a CSV file."""
        return pd.read_csv(path)
