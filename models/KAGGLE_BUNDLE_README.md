# AutoValue AI - Model Bundle

Developer: Arif Miah
Selected model: LightGBM
Training rows: 145,952
Held-out test rows: 25,886
Test MAE: USD 3,274.58
Test RMSE: USD 5,578.52
Test R²: 0.7838

## Contents
- best_model.joblib: fitted preprocessing and regression model
- inference.py: standalone prediction helper
- feature_schema.json: input contract, domains, and category examples
- model_metadata.json: metrics, provenance, versions and limitations
- sample_request.json: example input
- requirements-inference.txt: exact dependency versions
- CSV/JSON and PNG reports: data audit, comparison, evaluation and explanation

## Local smoke test
Create an environment using Python 3.13.18 (or a compatible Python).
Install with: pip install -r requirements-inference.txt
Run: python inference.py

## Limitations
Predictions are historical US used-car asking prices in USD, not current market
or realized selling prices. Validate on recent external data before commercial use.
The model is scoped to years 1980-2022 and odometer 0-300000 miles,
with training prices 1000-100000 USD. Missing features may reduce reliability.
No raw dataset or VIN is included. Do not load unknown joblib files.
