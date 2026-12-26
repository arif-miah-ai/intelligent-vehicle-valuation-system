# AutoValue AI — Used Vehicle Price Prediction | Dashboard V1.1

An end-to-end machine learning regression project built by **Arif Miah**. It estimates historical US used-vehicle **listing asking prices in USD** using a fitted LightGBM pipeline, a FastAPI inference service, and a Streamlit dashboard. This is a portfolio demonstration, not a current-market appraisal or a guaranteed selling price.

## Project overview

- Dataset: [Craigslist Used Cars Dataset on Kaggle](https://www.kaggle.com/datasets/austinreese/craigslist-carstrucks-data) (listed CC0)
- Actual source: 295,451 listing rows; 171,838 rows after scope filtering and duplicate removal.
- Grouped train/validation/test split (VIN or feature fingerprint), CV, tuned model selection and independent test evaluation.
- Selected estimator: LightGBM (600 trees, 127 leaves, learning rate 0.03).
- Serialized pipeline contains preprocessing and model in one artifact.
- Single and CSV batch estimates, input validation, optional API key, evaluation visualizations and downloadable results.
- No raw data or VINs are shipped with this repository.




## 🌐 Live Application

| Service | Live URL |
|---|---|
| Interactive Dashboard | [Launch Application](https://intelligent-vehicle-valuation-system-ai.streamlit.app/) |
| FastAPI Backend | [Open API](https://intelligent-vehicle-valuation-system.onrender.com/) |
| Swagger Documentation | [API Docs](https://intelligent-vehicle-valuation-system.onrender.com/docs) |
| API Health Check | [Check Status](https://intelligent-vehicle-valuation-system.onrender.com/health) |
| Source Code | [GitHub Repository](https://github.com/arif-miah-ai/intelligent-vehicle-valuation-system) |

> The API is hosted on Render's free instance.
> Initial requests may experience a cold-start delay.

## Measured results

| Metric | Independent test result |
|---|---:|
| Final training rows | 145,952 |
| Test rows | 25,886 |
| Mean absolute error | $3,274.58 |
| Root mean squared error | $5,578.52 |
| R² | 0.7838 |
| MAPE | 35.23% |
| Median absolute error | $1,932.29 |
| Baseline MAE | $8,246.40 |
| Improvement vs baseline MAE | 60.29% |

![Validation model comparison](results/model_comparison.png)

![Independent test diagnostics](results/test_diagnostics.png)

### Evaluation limitations

The data is historical US asking-price data, not realized sales or current valuation. R² is not prediction accuracy. Grouped holdout does not measure future-market performance. The model is scoped to years 1980–2022, odometers 0–300,000 miles and training target prices $1,000–$100,000. Three negative outputs occurred on the original test set; the API rejects nonpositive/nonfinite estimates rather than clipping them. CatBoost was attempted but failed due to a cloning incompatibility; six other candidates completed CV. The size field was entirely missing and is always sent as null. No uncertainty interval is claimed. Validate on recent independent data before production commercial use.

## Architecture

```text
Kaggle dataset -> training notebook -> serialized preprocessing + LightGBM
                                          |
                                          v
                                   FastAPI /predict
                                          |
                                          v
                                Streamlit dashboard
```

## Dashboard V1.1 — interactive workspace

The original trained model, numerical dependencies, FastAPI service and endpoint contracts are unchanged (model v1.0.0). The frontend is v1.1.0 and uses a modular Streamlit interface with Plotly:

| Page | Features |
|---|---|
| Overview | Actual training/test metrics, validation chart and last session estimate |
| Price estimator | Validated vehicle form, demo/smoke-test presets, reset, result and JSON download |
| Vehicle comparison | Two or three vehicles in a single live batch call; price differences and CSV report |
| What-if analysis | Model estimates across a mileage, model-year or condition grid, with CSV export |
| Batch prediction | CSV preview, row-level validation, up to 100 live predictions, results and failure report |
| Model analytics | Selectable validation metrics, feature importance, test price-band and segment errors |
| Prediction history | Up to 100 successful single/comparison estimates per browser session; filter, clear and export |
| About & API | Model scope, readiness, endpoint documentation and profile links |

The frontend never fabricates a price when the API is offline. All prediction/scenario values come from the original API. The history is temporary session state, not persistent or cross-user storage. Scenario analysis is not causal; there are no calibrated confidence intervals or current market prices.

### Upgrade an existing V1 repository

Back up your current frontend (or create a Git branch). Copy `app.py`, the complete `dashboard/` folder, `.streamlit/config.toml`, and `requirements.txt` from this package into the existing project. Preserve any private `.streamlit/secrets.toml` and environment settings. Install updated requirements: `python -m pip install -r requirements.txt`. Restart Streamlit. Do not retrain or replace your model. The packaged model checksum matches the earlier V1.

## Repository

```text
autovalue-ai/
├── api/                 REST endpoints and input schemas
├── configs/             environment settings
├── data/                placeholders only
├── models/              actual Kaggle model and model contract
├── notebooks/           original training notebook
├── results/             actual evaluation CSV, JSON and plots
├── src/                 inference service and command-line smoke test
├── tests/               unit, endpoint and real-model tests
├── .github/workflows/   CI
├── .streamlit/          frontend theme
├── dashboard/           modular pages, helpers, CSS, API client
├── app.py               Streamlit dashboard entrypoint
├── requirements-api.txt
├── requirements.txt     frontend requirements
├── requirements-dev.txt
├── Dockerfile
├── docker-compose.yml
├── render.yaml
└── QUICKSTART_BANGLA.md
```

## Local setup (Anaconda / Windows)

Open Anaconda Prompt, then change into the extracted repository.

```bash
conda create -n autovalue-ai python=3.13 -y
conda activate autovalue-ai
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
python -m src.inference
python -m unittest discover -s tests -v
```

The exact numerical and model-library versions are preserved in `models/requirements-inference.txt`. The notebook trained on Python 3.13.18; use Python 3.13 where possible. The local sample estimate should be approximately $8,201.36 (the sample is a pipeline smoke request, not a market appraisal). The UI default vehicle differs in body type, so its estimate may differ.

Terminal 1:

```bash
conda activate autovalue-ai
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Terminal 2, in the same project directory:

```bash
conda activate autovalue-ai
python -m streamlit run app.py
```

Swagger: http://127.0.0.1:8000/docs  
Dashboard: http://127.0.0.1:8501

Enable real model integration tests in Windows Command Prompt:

```bat
set RUN_MODEL_TESTS=1
python -m unittest discover -s tests -v
```

On PowerShell, use `$env:RUN_MODEL_TESTS="1"`; on Linux/macOS, use `RUN_MODEL_TESTS=1 python -m unittest discover -s tests -v`.

## API endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | / | API information |
| GET | /health | Model readiness |
| GET | /metadata | Model card |
| GET | /schema | Feature contract |
| POST | /predict | Single vehicle estimate |
| POST | /predict/batch | Up to 100 estimates |

Example:

```json
{
  "year": 2014,
  "odometer": 119083,
  "manufacturer": "ford",
  "model": "f-150",
  "condition": "excellent",
  "cylinders": "4 cylinders",
  "fuel": "gas",
  "title_status": "clean",
  "transmission": "automatic",
  "drive": "4wd",
  "size": null,
  "type": "suv",
  "paint_color": "white",
  "state": "ca"
}
```

Expected sample response (rounded from the actual Kaggle smoke test):

```json
{
  "predicted_price_usd": 8201.36,
  "currency": "USD",
  "model": "LightGBM",
  "model_version": "1.0.0",
  "warnings": []
}
```

`year` and `odometer` are required. Categories are optional, trimmed and lowercased. Send `size` as null. The state, if supplied, must be a US state code or DC. Predictions outside the target training range are disclosed; nonpositive or nonfinite results are refused. Batch accepts `{"items":[ ... ]}` and returns indexed successes/errors; malformed input fails request validation.

## Deployment guide

**Render API:** create Web Service from the GitHub repository with Docker runtime, using the included Dockerfile and /health. If enabling an API key, generate a unique secret locally (e.g. `python -c "import secrets; print(secrets.token_urlsafe(32))"`) and set `AUTOVALUE_API_KEY` in Render environment variables. Never commit the secret.

**Streamlit Community Cloud:** deploy `app.py` from the repo; the root requirements.txt contains frontend dependencies. Add to app secrets:

```toml
AUTOVALUE_API_URL = "https://YOUR-RENDER-SERVICE.onrender.com"
AUTOVALUE_API_KEY = "YOUR-SECRET"
```

Omit the key if you intentionally leave the API open for demonstration. For real client-facing production, add suitable access control and rate limiting, monitoring, recent validation, and secure deployment. If using Docker locally, run `docker compose up --build`.

## Reproducibility

The original training notebook lives in notebooks/. Run it on Kaggle with the data attached. The exported model and original reports have been preserved. The source manifest is in models/ and the inference service checks the model, schema and metadata checksums before loading. Do not load joblib/pickle artifacts from untrusted sources.

## Developer

- Arif Miah — AI/ML Engineering 
- [GitHub](https://github.com/arif-miah-ai)
- [LinkedIn](https://www.linkedin.com/in/arif-miahai/)
- [Kaggle](https://www.kaggle.com/miadul)
