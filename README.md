# Indian eCourts Medallion Data Pipeline

This repository contains an end-to-end Data Engineering pipeline that automatically ingests, cleans, and transforms Indian court case data (simulating NJDG and eCourts) into a business-ready Analytics dashboard. 

The project implements a modern **Medallion Architecture** (Bronze, Silver, Gold) using a fully containerized, open-source tech stack.

![Tech Stack](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Apache Airflow](https://img.shields.io/badge/Airflow-017CEE?style=for-the-badge&logo=Apache%20Airflow&logoColor=white)
![dbt](https://img.shields.io/badge/dbt-FF694B?style=for-the-badge&logo=dbt&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-FFF000?style=for-the-badge&logo=duckdb&logoColor=black)
![Metabase](https://img.shields.io/badge/Metabase-509EE3?style=for-the-badge&logo=metabase&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)

---

## 🏗 Architecture Overview

The pipeline operates in three distinct layers to ensure data quality and historical tracking:

### 🥉 Bronze Layer (Ingestion)
* **What it does**: Python scripts simulate scraping individual case records (by CNR number) from the eCourts public portals. 
* **Storage**: Data is saved as raw, append-only `Parquet` files partitioned by ingestion date.
* **Data Quality**: Before moving downstream, the raw Parquet files are heavily validated against schema and null constraints using **Great Expectations**.

### 🥈 Silver Layer (Cleaning & History)
* **What it does**: Raw data is loaded into the **DuckDB** data warehouse using **dbt**.
* **Processing**: `dbt snapshots` are used to automatically track status changes (e.g., from `Pending` to `Disposed`) using **Slowly Changing Dimensions (SCD Type 2)**.
* **Standardization**: Dimensional modeling is applied to create clean tables like `dim_cases` and `dim_courts`, standardizing messy aliases via `dbt seed`.

### 🥇 Gold Layer (Analytics Marts)
* **What it does**: The Silver data is aggregated into highly-performant, business-ready facts and marts using `dbt`.
* **Output**: Fact tables like `mart_pendency` are materialized to instantly answer complex queries, such as "Average pendency days by Court Type" or "Case resolution velocity".

---

## ⚙️ Orchestration & BI

* **Apache Airflow**: The entire DAG (from Python scraping -> Data Quality -> dbt snapshots -> dbt runs) is orchestrated sequentially using Dockerized Airflow, scheduled to run daily.
* **Metabase**: A Dockerized Metabase instance connects natively to the local DuckDB file to visualize the Gold Layer tables via interactive Dashboards.

---

## 🚀 How to Run Locally

### Prerequisites
* Docker and Docker Compose
* Python 3.9+ (if running scrapers locally outside of Airflow)

### 1. Start the Infrastructure
Bring up the Airflow Scheduler, Airflow Webserver, Postgres (for Airflow backend), Redis, and Metabase using docker-compose:
```bash
docker-compose up -d
```

### 2. Trigger the Pipeline
1. Navigate to the Airflow UI at `http://localhost:8080` (Default login: `airflow` / `airflow`).
2. Unpause the `njdg_medallion_pipeline` DAG.
3. Click the Play button to manually trigger a DAG run.
4. Watch as Airflow automatically runs the Bronze ingestion, Great Expectations validation, and dbt transformations!

### 3. View the Dashboards
1. Navigate to the Metabase UI at `http://localhost:3000`.
2. Configure a new database connection selecting **DuckDB**.
3. Point the connection to the generated `/data/njdg_warehouse.duckdb` file.
4. Browse the `main_gold` schema to build analytical charts on court delays and backlogs!

---

## 📂 Project Structure

```text
├── airflow/
│   └── dags/                # Airflow DAG definitions
├── data/
│   ├── bronze/              # Partitioned raw Parquet files
│   └── njdg_warehouse.duckdb # The actual DuckDB database file (ignored in git)
├── dbt_project/
│   ├── models/              # dbt SQL models (Silver and Gold)
│   ├── snapshots/           # SCD Type 2 tracking
│   └── seeds/               # Reference data mapping (court aliases)
├── scripts/                 # Python ingestion & Great Expectations scripts
├── docker-compose.yml       # Infrastructure orchestration
└── requirements.txt         # Python dependencies
```
