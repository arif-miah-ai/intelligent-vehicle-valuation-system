# AutoValue AI V1.1 — Professional Dashboard

Developer: Arif Miah

## নতুন ZIP থেকে চালানো

পুরোনো প্রজেক্টের ওপর সরাসরি Extract না করে নতুন folder-এ Extract করুন। তারপর Anaconda Prompt-এ নতুন `autovalue-ai` folder-টি open করুন।

```cmd
conda activate autovalue-ai
python -m pip install -r requirements-dev.txt
set RUN_MODEL_TESTS=1
python -m unittest discover -s tests -v
```

প্রথম Anaconda Prompt:

```cmd
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

দ্বিতীয় Anaconda Prompt (একই folder এবং environment):

```cmd
conda activate autovalue-ai
python -m streamlit run app.py
```

Swagger: http://127.0.0.1:8000/docs

Dashboard: http://127.0.0.1:8501

## পুরোনো GitHub project-এ শুধু UI upgrade

পুরোনো files backup বা Git branch তৈরি করুন। নতুন ZIP থেকে:

- app.py
- dashboard/ সম্পূর্ণ folder
- .streamlit/config.toml
- requirements.txt
- tests/test_dashboard_data.py (নতুন tests)

কপি করুন। Private .streamlit/secrets.toml, .env এবং API server configuration অপরিবর্তিত রাখুন।

```cmd
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

আগের LightGBM model ও FastAPI অপরিবর্তিত; পুনরায় training লাগবে না।

## নতুন সুবিধা

Overview, Price Estimator, Vehicle Comparison, What-if Analysis, CSV Batch Prediction, Model Analytics, Prediction History ও About/API। Plotly charts-এ hover করে data দেখুন, zoom করুন এবং chart toolbar থেকে chart download করুন।

Prediction history শুধু বর্তমান browser session-এ সর্বশেষ 100টি single/comparison prediction রাখে। স্থায়ী database নয়। What-if chart-এর প্রতিটি estimate live API থেকে আসে এবং পরিবর্তনের causal effect বা বর্তমান বাজারদর নির্দেশ করে না।

Demo preset-এর historical prediction প্রায় USD 12,313.51; smoke test preset-এর body type SUV হওয়ায় প্রায় USD 8,201.36।

Live deploy করতে README এবং আগের Render/Streamlit secrets configuration ব্যবহার করুন।
