# Packaging and integration verification

Date: 2026-12-25

- Source archive ZIP CRC: passed.
- All 27 Kaggle bundle SHA-256 manifest entries: matched.
- Original serialized model preserved byte-for-byte.
- Execution environment: Linux, Python 3.12.16, exact numerical/model-library versions from Kaggle (Kaggle used Python 3.13.18).
- 21 automated tests: all passed, including three actual-model integration tests.
- Actual model sample inference: $8,201.36 (matches Kaggle smoke request to cents).
- Actual model batch prediction: matched single prediction.
- Uvicorn live health: HTTP 200, model loaded.
- Streamlit AppTest: initial screen ran without exceptions; submitting the form called the actual live API and displayed a positive estimated historical asking price. The UI default body type differs from the original Kaggle sample.
- Python compile checks: passed.
- LightGBM/scikit-learn emitted a feature-name warning for the encoded matrix; predictions matched exactly to cents. No warning was hidden.
- Windows, Docker and hosted deployment are not exercised here. No GitHub/Render/Streamlit Cloud deployment has been performed.
