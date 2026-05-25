FROM python:3.11-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends gcc libpq-dev && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir \
    anthropic==0.18.0 \
    sqlalchemy==2.0.25 \
    psycopg2-binary==2.9.9 \
    fastapi==0.109.0 \
    uvicorn==0.27.0 \
    streamlit==1.31.0 \
    pydantic==2.5.3 \
    python-dotenv==1.0.0 \
    requests==2.31.0
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1
EXPOSE 8000 8501
