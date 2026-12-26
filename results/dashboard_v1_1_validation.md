# AutoValue AI V1.1 dashboard validation

Date: 2026-12-26

- Linux/Python 3.12.16 with **exact original numerical/model-library versions**, Streamlit 1.69.0, Plotly 6.9.0.
- Python compilation: passed.
- 30 automated tests passed, including 9 dashboard data tests and 3 actual-model integration tests.
- Model SHA-256 unchanged: 43e05617fca3560c855da730f4eb8253b13828ff2ab12fb9c5218c9ba502c76f. Original API, configs, src inference service, and model files byte-identical.
- All 8 Streamlit pages opened with AppTest without exceptions. Actual backend started and /health returned HTTP 200.
- Live single estimation: USD 12,313.51 (pickup preset); USD 8,201.36 (smoke-test SUV preset).
- Live vehicle comparison: 2 and 3 vehicle configurations succeeded.
- Live What-if analysis: base plus 7 mileage scenario estimates succeeded.
- Live CSV upload using Streamlit AppTest: 3 rows, 2 successful real predictions, one invalid year reported without sending it to the API.
- History: 4 successful estimates retained during a single/comparison flow.
- Analytics: validation metric switched to R² without an exception, other evaluation charts built from saved real artifacts.
- Original score/price limitations retained. Known feature-name warning from the original model stack is not hidden.
- Chromium executable was unavailable and its download was blocked. Physical browser layout/screenshot and mobile viewport inspection were not performed. AppTest validates widget logic but is not a substitute for visual inspection.
- Windows and hosted deployment not exercised for this upgraded frontend. No GitHub / Render / Streamlit Cloud actions performed.
