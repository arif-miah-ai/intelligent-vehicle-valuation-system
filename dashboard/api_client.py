"""Server-side API access. API keys never appear in the interface or exports."""
import os
import requests
import streamlit as st

def setting(name, default=""):
    if os.getenv(name):
        return os.environ[name]
    try:
        return str(st.secrets.get(name, default))
    except Exception:
        return default

API = setting("AUTOVALUE_API_URL", "http://127.0.0.1:8000").rstrip("/")
KEY = setting("AUTOVALUE_API_KEY")

def request(method, path, payload=None):
    headers = {"X-API-Key": KEY} if KEY else {}
    try:
        response = requests.request(method, API + path, json=payload, headers=headers, timeout=(8,90))
        if not response.ok:
            try:
                detail = response.json().get("detail", response.reason)
            except (ValueError, AttributeError):
                detail = response.reason
            return None, f"API {response.status_code}: {detail}"
        result = response.json()
        if not isinstance(result, dict):
            return None, "Unexpected API response."
        return result, None
    except (requests.RequestException, ValueError) as exc:
        return None, f"Could not reach the API ({type(exc).__name__}). Start the backend or verify its configured URL."

@st.cache_data(ttl=30, show_spinner=False)
def health(api_url):
    try:
        response = requests.get(api_url + "/health", timeout=(4,8))
        if response.ok and response.json().get("model_loaded") is True:
            return True
    except (requests.RequestException, ValueError, AttributeError):
        pass
    return False
