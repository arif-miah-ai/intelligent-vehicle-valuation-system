# AutoValue AI — Local setup (Windows)

## 1. ZIP extract
ZIP extract করার পর autovalue-ai folder-টি VS Code-এ open করো।
Dataset download করতে হবে না; trained LightGBM model ও reports included।

## 2. Anaconda Prompt থেকে environment বানাও
```bat
cd /d "C:\path\to\autovalue-ai"
conda create -n autovalue-ai python=3.13 -y
conda activate autovalue-ai
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```
Path-টি তোমার আসল folder location দিয়ে বদলাবে।

## 3. প্রথমে local smoke test
```bat
python -m src.inference
```
Expected sample prediction: প্রায় 8,201.36 USD। এটি Kaggle smoke-test request-টির result, বর্তমান বাজারের price নয়।

```bat
set RUN_MODEL_TESTS=1
python -m unittest discover -s tests -v
```

## 4. FastAPI run
```bat
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```
Swagger: http://127.0.0.1:8000/docs  
Health: http://127.0.0.1:8000/health

## 5. দ্বিতীয় Anaconda Prompt
```bat
cd /d "C:\path\to\autovalue-ai"
conda activate autovalue-ai
python -m streamlit run app.py
```
Dashboard: http://127.0.0.1:8501

API বন্ধ রাখলে dashboard prediction করতে পারবে না।

## 6. Next
Local inference, API, dashboard এবং tests সফল হওয়ার পর GitHub-এ push → Render API → Streamlit Cloud → GitHub Release v1.0.0 → Upwork Project Catalog।

কোনো problem হলে exact error message share করো। Model-এর dependencies আন্দাজে upgrade/downgrade কোরো না।
