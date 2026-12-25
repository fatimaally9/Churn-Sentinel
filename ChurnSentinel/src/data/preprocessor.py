"""
Preprocessor module for ChurnSentry.

Handles raw customer data, applies data quality checks, handles missing values
and outliers, and engineers 30 sophisticated features for churn prediction.
"""

import logging
import pandas as pd
import numpy as np
from typing import List, Optional, Tuple
from sklearn.preprocessing import MinMaxScaler

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


class DataQualityError(Exception):
    """Exception raised for data quality issues in the input."""
    pass


class CustomerPreprocessor:
    """
    Cleans, validates, and engineers features for Telco-style customer data.
    """

    CRITICAL_COLUMNS = [
        'customer_id', 'tenure_months', 'monthly_charges', 'total_charges',
        'contract_type', 'payment_method', 'internet_service', 'phone_service',
        'tech_support', 'online_security', 'num_products', 'has_partner',
        'has_dependents', 'paperless_billing', 'age_group', 'last_complaint_days',
        'support_tickets_6m', 'nps_score', 'last_login_days', 'avg_session_minutes'
    ]

    def __init__(self, apply_iqr_outliers: bool = True):
        """
        Initialize the preprocessor.

        Args:
            apply_iqr_outliers (bool): Whether to cap outliers using the IQR method.
        """
        self.apply_iqr_outliers = apply_iqr_outliers
        self.scaler = MinMaxScaler()
        self.feature_columns: List[str] = []
        self._is_fit = False

    def _validate_data(self, df: pd.DataFrame) -> None:
        """
        Check for missing critical fields and general data quality.

        Args:
            df: Input dataframe.
            
        Raises:
            DataQualityError: If critical columns are missing or data is malformed.
        """
        logger.info("Validating data quality...")
        missing_cols = [col for col in self.CRITICAL_COLUMNS if col not in df.columns]
        if missing_cols:
            raise DataQualityError(f"Missing critical columns: {missing_cols}")

        if df['customer_id'].isnull().any():
            raise DataQualityError("Found null values in customer_id.")

        logger.info("Data validation passed.")

    def _handle_outliers_iqr(self, df: pd.DataFrame, columns: List[str]) -> pd.DataFrame:
        """
        Caps outliers for specified numeric columns using the Interquartile Range (IQR) method.

        Args:
            df: Input dataframe.
            columns: List of numeric columns to apply IQR capping.

        Returns:
            DataFrame with outliers capped.
        """
        df_clean = df.copy()
        for col in columns:
            if pd.api.types.is_numeric_dtype(df_clean[col]):
                Q1 = df_clean[col].quantile(0.25)
                Q3 = df_clean[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                outliers_count = ((df_clean[col] < lower_bound) | (df_clean[col] > upper_bound)).sum()
                if outliers_count > 0:
                    logger.info(f"Capping {outliers_count} outliers in column '{col}'.")
                    df_clean[col] = np.where(df_clean[col] < lower_bound, lower_bound, df_clean[col])
                    df_clean[col] = np.where(df_clean[col] > upper_bound, upper_bound, df_clean[col])
        return df_clean

    def _engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Engineers 30 derived features from the base customer data.

        Args:
            df: Pre-validated dataframe.

        Returns:
            Dataframe with new engineered features.
        """
        logger.info("Engineering 30 sophisticated features for churn prediction...")
        df_eng = df.copy()

        # Handle potential zero division in tenure
        safe_tenure = df_eng['tenure_months'].replace(0, 1)

        # 1. revenue_per_month_ratio
        df_eng['revenue_per_month_ratio'] = df_eng['total_charges'] / safe_tenure / df_eng['monthly_charges'].replace(0, 1)
        
        # 2. tenure_bucket (Mapped to ordinal numeric for scaling: new=0, growing=1, mature=2, loyal=3)
        conditions = [
            (df_eng['tenure_months'] <= 6),
            (df_eng['tenure_months'] > 6) & (df_eng['tenure_months'] <= 24),
            (df_eng['tenure_months'] > 24) & (df_eng['tenure_months'] <= 60),
            (df_eng['tenure_months'] > 60)
        ]
        df_eng['tenure_bucket'] = np.select(conditions, [0, 1, 2, 3], default=0)
        
        # 3. product_penetration_score
        # Assuming max possible products is maybe 6 based on typical telco
        df_eng['product_penetration_score'] = df_eng['num_products'] / 6.0
        
        # 4. engagement_score
        # More avg_session minutes and fewer last_login_days mean higher engagement
        df_eng['engagement_score'] = df_eng['avg_session_minutes'] / (df_eng['last_login_days'].replace(0, 0.5) + 1)
        
        # 5. support_burden_score
        df_eng['support_burden_score'] = df_eng['support_tickets_6m'] / safe_tenure
        
        # 6. contract_risk_score
        # Month-to-month = high risk (1.0), One year = medium (0.5), Two year = low (0.0)
        contract_map = {'month-to-month': 1.0, 'one_year': 0.5, 'two_year': 0.0}
        df_eng['contract_risk_score'] = df_eng['contract_type'].str.lower().str.replace(' ', '_').map(contract_map).fillna(1.0)
        
        # 7. payment_reliability_score
        # Auto payments = highly reliable, manual = less
        payment_map = {'credit_card_auto': 1.0, 'bank_transfer_auto': 0.9, 'electronic_check': 0.2, 'mailed_check': 0.1}
        df_eng['payment_reliability_score'] = df_eng['payment_method'].str.lower().str.replace(' ', '_').map(payment_map).fillna(0.5)

        # 8. lifetime_value_estimate
        # Rough LTV metric: Total charges * (1 + tenure/100)
        df_eng['lifetime_value_estimate'] = df_eng['total_charges'] * (1 + df_eng['tenure_months'] / 100)

        # 9. price_sensitivity_index
        # High monthly charges but low tenure or high complaint recency -> highly sensitive
        df_eng['price_sensitivity_index'] = df_eng['monthly_charges'] / (safe_tenure * df_eng['nps_score'].replace(0, 1))

        # 10. service_depth_score
        tech_mapped = df_eng['tech_support'].map({'yes': 1, 'no': 0, 'no_internet_service': 0}).fillna(0)
        sec_mapped = df_eng['online_security'].map({'yes': 1, 'no': 0, 'no_internet_service': 0}).fillna(0)
        df_eng['service_depth_score'] = tech_mapped + sec_mapped

        # 11. complaint_recency_flag
        # High if complained in last 30 days
        df_eng['complaint_recency_flag'] = (df_eng['last_complaint_days'] <= 30).astype(int)

        # 12. nps_risk_category
        # Detractors (0-6) -> 1.0 risk, Passives (7-8) -> 0.5, Promoters (9-10) -> 0.0
        nps_cond = [
            df_eng['nps_score'] <= 6,
            (df_eng['nps_score'] > 6) & (df_eng['nps_score'] <= 8),
            df_eng['nps_score'] > 8
        ]
        df_eng['nps_risk_category'] = np.select(nps_cond, [1.0, 0.5, 0.0], default=0.5)

        # 13. digital_engagement_score
        paperless = df_eng['paperless_billing'].map({'yes': 1, 'no': 0}).fillna(0)
        df_eng['digital_engagement_score'] = paperless * df_eng['engagement_score']

        # 14. loyalty_composite_score
        df_eng['loyalty_composite_score'] = (df_eng['tenure_months'] * df_eng['nps_score']) / df_eng['monthly_charges'].replace(0, 1)

        # 15. account_activity_index
        df_eng['account_activity_index'] = df_eng['avg_session_minutes'] * df_eng['num_products']

        # 16. hardware_dependency_score
        internet_mapped = df_eng['internet_service'].map({'fiber_optic': 2, 'dsl': 1, 'no': 0}).fillna(0)
        df_eng['hardware_dependency_score'] = internet_mapped + tech_mapped

        # 17. early_churn_risk
        df_eng['early_churn_risk'] = np.where(df_eng['tenure_months'] < 3, df_eng['monthly_charges'] / 100.0, 0)

        # 18. tech_literacy_proxy
        df_eng['tech_literacy_proxy'] = paperless + sec_mapped + tech_mapped + df_eng['digital_engagement_score']

        # 19. family_unit_stability
        partner = df_eng['has_partner'].map({'yes': 1, 'no': 0}).fillna(0)
        dependents = df_eng['has_dependents'].map({'yes': 1, 'no': 0}).fillna(0)
        df_eng['family_unit_stability'] = partner + dependents

        # 20. security_mindedness
        df_eng['security_mindedness'] = sec_mapped * internet_mapped

        # 21. overall_cost_burden
        df_eng['overall_cost_burden'] = df_eng['total_charges'] / (df_eng['nps_score'].replace(0, 1) * 100)

        # 22. cost_to_serve_index
        df_eng['cost_to_serve_index'] = (df_eng['support_tickets_6m'] * 50) + (df_eng['last_complaint_days'] < 30).astype(int) * 100

        # 23. predicted_remaining_tenure_baseline
        # Heuristic: NPS * 2 + tenure - tickets
        df_eng['predicted_remaining_tenure'] = (df_eng['nps_score'] * 2) + df_eng['tenure_months'] - (df_eng['support_tickets_6m'] * 2)
        
        # 24. churn_probability_heuristic
        df_eng['churn_probability_heuristic'] = (df_eng['contract_risk_score'] * 0.4) + (df_eng['nps_risk_category'] * 0.4) + (df_eng['support_burden_score'] * 0.2)
        
        # 25. recent_friction_score
        df_eng['recent_friction_score'] = (100 / (df_eng['last_complaint_days'].replace(0, 1) + 1)) * df_eng['support_tickets_6m']

        # 26. interaction_frequency
        df_eng['interaction_frequency'] = df_eng['avg_session_minutes'] / (df_eng['last_login_days'].replace(0, 1) + 1)

        # 27. high_value_flag
        # Flag if total charges > 80th percentile (will adjust naturally with min-max scaling)
        df_eng['high_value_flag'] = (df_eng['monthly_charges'] > df_eng['monthly_charges'].median()).astype(float)

        # 28. demographics_risk_score
        # Assume younger (e.g., 18-25) has higher churn in general telco, older has lower check. Map ordinal loosely.
        age_map = {'18-25': 1.0, '26-35': 0.8, '36-50': 0.5, '51-65': 0.3, '65+': 0.1}
        df_eng['demographics_risk_score'] = df_eng['age_group'].map(age_map).fillna(0.5)

        # 29. billing_friction
        df_eng['billing_friction'] = (1 - paperless) * df_eng['contract_risk_score']

        # 30. cross_sell_opportunity_score
        df_eng['cross_sell_opportunity_score'] = df_eng['loyalty_composite_score'] * (1 - df_eng['product_penetration_score'])

        # Store engineered feature names
        new_columns = set(df_eng.columns) - set(df.columns)
        self.engineered_features = list(new_columns)

        return df_eng
        
    def fit(self, df: pd.DataFrame) -> 'CustomerPreprocessor':
        """
        Fit the preprocessor on the data (calculate scaling factors, etc.).
        """
        self._validate_data(df)
        df_clean = df.copy()

        # Handle numeric conversion for core fields just in case
        for col in ['total_charges', 'monthly_charges']:
            df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce').fillna(0)

        df_eng = self._engineer_features(df_clean)
        
        numeric_cols = df_eng.select_dtypes(include=[np.number]).columns.tolist()
        self.feature_columns = numeric_cols

        if self.apply_iqr_outliers:
            df_eng = self._handle_outliers_iqr(df_eng, self.feature_columns)

        logger.info("Fitting MinMaxScaler on feature columns...")
        self.scaler.fit(df_eng[self.feature_columns])
        self._is_fit = True
        return self

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Transform the dataset applying validation, engineering, outlier capping, and scaling.
        All engineered features are scaled to 0-1.
        """
        if not self._is_fit:
            raise RuntimeError("Preprocessor must be fitted before calling transform().")
            
        self._validate_data(df)
        df_clean = df.copy()

        # Numeric conversion
        for col in ['total_charges', 'monthly_charges']:
            df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce').fillna(0)

        df_eng = self._engineer_features(df_clean)
        
        if self.apply_iqr_outliers:
            df_eng = self._handle_outliers_iqr(df_eng, self.feature_columns)

        logger.info("Applying MinMaxScaler to normalize numeric features to 0-1 range...")
        # Only scale the columns that were present during fit
        cols_to_scale = [c for c in self.feature_columns if c in df_eng.columns]
        
        df_eng[cols_to_scale] = self.scaler.transform(df_eng[cols_to_scale])
        
        logger.info("Transformation complete.")
        return df_eng

    def fit_transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Fit the preprocessor and then transform the data."""
        return self.fit(df).transform(df)
