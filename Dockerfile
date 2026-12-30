FROM apache/airflow:3.1.5

USER airflow

RUN python -m pip install --no-cache-dir polars==2.2.0
