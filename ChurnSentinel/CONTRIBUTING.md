# Contributing to ChurnSentinel

This guide covers local development and contribution practices for the portfolio project.

## Development setup

1. Fork and clone the repository.
2. Create and activate a virtual environment:

   ```bash
   python -m venv venv && source venv/bin/activate
   ```

3. Install the dependencies with `pip install -r requirements.txt`.
4. Copy `.env.example` to `.env` and configure the variables locally.
5. Run the test suite with `pytest tests/`.

Never commit real environment credentials.

## Code conventions

- Follow PEP 8 for Python code.
- Use `pydantic` for data validation where appropriate.
- Include type hints and a short docstring for new methods.

## Adding a business type

1. Open `src/interventions/recommender.py`.
2. Find `SUPPORTED_BUSINESS_TYPES`.
3. Add the new string, for example `"fintech"`.
4. Optionally include business-specific messaging prompts in the recommendation blocks.

## Adding an intervention channel

1. Locate the LLM prompts for communication channels in `src/interventions/recommender.py`.
2. Update the checkboxes in the Campaign Planner within `dashboard/app.py` (for example, to include Direct Mail).
3. Adjust the `CostModel` if the new channel has substantially different baseline costs.

## Pull requests

Include a short title such as `feat: Added [X] Channel Integration`, a description of the problem and solution, and the results of `pytest`.
