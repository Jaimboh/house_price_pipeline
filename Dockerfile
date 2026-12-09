FROM python:3.12-slim AS model
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY training training
COPY api api

FROM model AS orchestration
RUN python -m venv /opt/airflow && /opt/airflow/bin/pip install --no-cache-dir apache-airflow==2.10.5 --constraint https://raw.githubusercontent.com/apache/airflow/constraints-2.10.5/constraints-3.12.txt
COPY dags dags
