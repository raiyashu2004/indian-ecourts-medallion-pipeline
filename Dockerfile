FROM apache/airflow:2.8.1-python3.11

USER root
# Install system dependencies required by opencv-python (used by ddddocr)
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        libgl1 \
        libglib2.0-0 \
    && apt-get autoremove -yqq --purge \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

USER airflow
# Install the project's Python dependencies
COPY requirements.txt /requirements.txt
# Create an isolated virtual environment for the pipeline dependencies to prevent pip resolution conflicts
RUN python -m venv /opt/airflow/pipeline_venv \
    && export PIP_USER=false \
    && /opt/airflow/pipeline_venv/bin/pip install --no-cache-dir --upgrade pip \
    && /opt/airflow/pipeline_venv/bin/pip install --no-cache-dir -r /requirements.txt
