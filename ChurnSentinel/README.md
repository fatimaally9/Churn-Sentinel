# ChurnSentinel

**AI-assisted customer churn prediction and retention planning**

**Portfolio maintainer:** Fatima Ali  
**University:** Middlesex University Dubai  
**Degree:** BSc Artificial Intelligence and Data Science

ChurnSentinel is a portfolio prototype exploring how customer analytics and AI can help businesses identify churn risk and plan cost-effective retention activities. It brings together data preprocessing, risk scoring, customer segmentation, intervention recommendations, ROI calculations and dashboard visualisation.

> **Project status:** This is a demonstration based on the supplied project files. The current predictor uses an LLM to simulate ensemble predictions, and the exploratory notebook generates synthetic customer data and includes illustrative performance results. The ensemble design, metrics and operating limits below are retained from the supplied technical specification; they are not independently validated results from a trained model. The original application code and screenshots are unchanged.

## Business problem

Customer churn reduces recurring revenue and makes sustainable growth harder. Predicting that a customer is likely to leave is helpful, but a risk score alone does not tell a business which action to take or whether an incentive is financially worthwhile.

Retention decisions should consider the customer's risk level, the reasons behind that risk, their expected lifetime value (LTV), suitable communication channels and the likely cost of an intervention.

## Proposed solution

The proposed workflow combines telecommunications-style customer data, 30 engineered behavioural features and an ensemble design based on XGBoost, Random Forest and Logistic Regression. It prioritises recall through F2-score optimisation and uses AI-assisted recommendations to suggest customer-specific actions. The ROI model helps assess whether a retention intervention is worth pursuing.

## System architecture

```text
                        ┌─────────────────────┐
   [Customer Telemetry] │  Data Preprocessor  │     ┌───────────────┐
       ───────>         │  (30 Eng. Features) │ ──> │ Ensemble Model│
                        └─────────────────────┘     │  [XGB,RF,LR]  │
                                                    └──────┬────────┘
                                                           │
┌──────────────────────┐                                   v
│   CRM / SMS / Email  │                          ┌─────────────────┐
│     (Execution)      │ <──── [Recommender] <─── │   Calibrator    │
└──────────────────────┘       (ROI Models)       └─────────────────┘
```

## Core features and design goals

- **Churn prediction:** An ensemble design combining XGBoost, Random Forest and Logistic Regression.
- **AI-assisted retention:** Tailored intervention messages designed to stay under 160 characters.
- **Financial assessment:** ROI-based guardrails intended to prevent negative-margin interventions.
- **API access:** A FastAPI service with JWT authentication and a specified rate limit of 100 requests per hour.
- **Interactive dashboard:** A Streamlit interface for exploring risk and retention recommendations.
- **Explainable AI:** SHAP summary integration and identification of the top three churn drivers.

## Dashboard screenshots

The following original screenshots illustrate the interface. They retain the original application branding because no screenshot or source-code changes have been made.

### Overview
![Dashboard overview](screenshots/1.png)

### Segments
![Customer segments](screenshots/2.png)

### Analytics
![Analytics](screenshots/3.png)

### Campaigns
![Campaign planning](screenshots/4.png)

### Scheduler
![Scheduler](screenshots/5.png)

### Integrations
![Integrations](screenshots/6.png)

### Settings
![Settings](screenshots/7.png)

## Technology stack

| Layer | Technology | Purpose |
| --- | --- | --- |
| Backend | FastAPI / Python 3.9 | Asynchronous API and model serving |
| Authentication | python-jose | Stateless JWT validation |
| Data preparation | Pandas / NumPy | Feature transformation and manipulation |
| Prediction | Scikit-Learn | Calibrated modelling |
| Text generation | OpenAI `gpt-4` | Customer intervention messaging (design specification) |
| Frontend | Vanilla JS / Chart.js | Web dashboard and interactive charts |

## Model specification

The supplied design describes the following configuration and reference values.

| Component | Specification |
| --- | --- |
| Training data | 100,000 Telco records, Q1 2019–Q4 2023 |
| Algorithm | Voting Classifier: XGBoost (70%), Random Forest (20%), Logistic Regression (10%) |
| Feature engineering | 30 derived features; SMOTE and class weights |
| Calibration | Platt scaling (Isotonic Regression) |
| Global AUC-ROC | 0.891 |
| Precision | 0.84 |
| Recall | 0.79 |
| Threshold | 0.42, optimised for F2 score to prioritise recall |

These values describe the supplied model specification, rather than measured performance verified in this portfolio version. The included notebook uses synthetic data and mock results. The predictor currently requests structured, simulated predictions from `gpt-4o-mini`; the archive does not include trained ensemble weights or the stated original training dataset.

## Design constraints

| Parameter | Limit | Rationale |
| --- | --- | --- |
| Maximum batch size | 500 customers per request | Helps avoid synchronous HTTP timeouts |
| Minimum tenure | 6 months | Accounts with less history may have insufficient behavioural data |
| API rate limit | 100 requests per hour | Intended to manage request volume against OpenAI endpoints |
| Intervention budget | > LTV / 10 | Specified cutoff to prevent negative-payback strategies |

The table documents the supplied design constraints; not all are demonstrably enforced by the prototype.

## Repository structure

```text
ChurnSentinel/
├── dashboard/          # Streamlit dashboard
├── dashboard_web/      # HTML, CSS and JavaScript dashboard
├── notebooks/          # Exploratory data analysis
├── screenshots/        # Original dashboard screenshots
├── src/
│   ├── api/            # Authentication, routes and schemas
│   ├── data/           # Loading, validation and preprocessing
│   ├── explainability/ # SHAP utilities and reports
│   ├── interventions/  # Recommendations, campaigns and cost model
│   └── models/         # Predictor, calibration, registry and threshold
├── tests/              # Predictor and intervention tests
├── .env.example        # Example environment configuration
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## API documentation

### 1. Authentication (login)

```bash
curl -X POST "http://localhost:8000/auth/token" \
     -H "Content-Type: application/x-www-form-urlencoded" \
     -d "username=admin&password=secure"
```

### 2. Predict the churn risk of one customer (Bearer token required)

```bash
curl -X POST "http://localhost:8000/api/v1/predict/churn" \
     -H "Authorization: Bearer <TOKEN>" \
     -H "Content-Type: application/json" \
     -d '{
          "customer_id": "CUST-X1",
          "tenure_months": 15,
          "monthly_charges": 89.9,
          "total_charges": 1345.5,
          "business_type": "saas",
          "products": "premium_tier",
          "features": {}
         }'
```

## JWT authentication

The core `/api/v1/*` routes use OAuth2 with Password Flow. The following Python example demonstrates token retrieval and creation of an authorisation header.

```python
import httpx
res = httpx.post("http://localhost:8000/auth/token", data={"username":"admin", "password":"password"})
token = res.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}
```

The login implementation is a mock and accepts non-empty credentials. It is intended for local demonstration, not public production deployment.

## Supported business types

| Business type | Retention focus |
| --- | --- |
| `medspa` | Service and booking discounts |
| `telecom` | Month-to-month contract migration and hardware offers |
| `saas` | Usage and onboarding difficulties |
| `retail` | Cart abandonment and loyalty rewards |
| `real_estate` | Personalised concierge calls |

## ROI calculation

The cost model evaluates whether the expected value of a retention action justifies the cost:

$$ \text{ROI} = \left( \frac{(\text{LTV} \times P(\text{Success})) - \text{Intervention Cost}}{\text{Intervention Cost}} \right) \times 100 $$

According to the supplied methodology, an intervention is flagged as **Skip** if the ROI is below `0%` or the execution cost exceeds the daily run rate over a 90-day payback period.

## Getting started

1. Install Python 3.9+ and Docker with Docker Compose.
2. Copy `.env.example` to `.env` locally.
3. Set your own `OPENAI_API_KEY` and `JWT_SECRET` in that file. Never commit the real `.env` file to GitHub.
4. Start the services:

```bash
docker-compose up --build -d
```

- Streamlit dashboard: http://localhost:8501
- FastAPI documentation: http://localhost:8000/docs

The HTML dashboard can also be opened locally from `dashboard_web/index.html` to explore its interface.

## Development and testing

Create a virtual environment, install the supplied requirements and run:

```bash
pip install -r requirements.txt
pytest tests/
```

The project includes tests for prediction and intervention workflows. Additional development dependencies and production security hardening may be required. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Future improvements

- Direct HubSpot and Salesforce integration.
- Adaptive budget allocation using multi-armed bandits.
- Real-time SHAP dependency graphs in the dashboard.

## Attribution and licensing

This portfolio adaptation retains the supplied implementation and assets. The supplied README indicated MIT licensing, but the archive did not contain a standalone licence or copyright notice. Confirm redistribution permission and preserve any required original notices before publishing the repository.
