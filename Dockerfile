FROM python:3.13-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
COPY requirements-api.txt ./
COPY models/requirements-inference.txt models/requirements-inference.txt
RUN pip install -r requirements-api.txt
COPY configs configs
COPY api api
COPY src src
COPY models models
RUN useradd -m appuser
USER appuser
EXPOSE 8000
CMD ["sh", "-c", "exec uvicorn api.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
