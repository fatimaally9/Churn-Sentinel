"""
Data validator module using Pydantic.
"""

from pydantic import BaseModel, ConfigDict
from typing import Optional

class CustomerRecord(BaseModel):
    """Pydantic model for validating incoming customer data."""
    model_config = ConfigDict(strict=False)

    customer_id: str
    tenure_months: int
    monthly_charges: float
    total_charges: float
    contract_type: str
    payment_method: str
    internet_service: str
    phone_service: str
    tech_support: str
    online_security: str
    num_products: int
    has_partner: str
    has_dependents: str
    paperless_billing: str
    age_group: str
    last_complaint_days: int
    support_tickets_6m: int
    nps_score: float
    last_login_days: int
    avg_session_minutes: float
