# Climate & Time-Series Data Processing Pipeline

A production-style Python data pipeline that ingests real weather data from two third-party APIs, cleans and validates it, aggregates hourly records to daily summaries, saves as Apache Parquet, and runs automated data quality and drift monitoring.

Built to mirror real data engineering workflows used in climate and weather technology companies.

---

## Projects

### Project 1 — Climate Data Pipeline
Ingests weather data from two different third-party REST APIs in two different formats (CSV and JSON), applies a full cleaning and validation pipeline, aggregates hourly data into daily summaries, and stores the output as Apache Parquet for downstream analytics.

**What it does step by step:**
- Fetches 336 hours of real Boston weather data (temperature, precipitation, windspeed) from Open-Meteo Forecast API and saves as raw CSV
- Fetches 10 years of historical climate normals from Open-Meteo Climate API and saves as raw JSON
- Cleans data: timestamp type casting, deduplication, null imputation using column means, outlier removal using physical bounds
- Aggregates 336 hourly records into 14 daily summaries (avg temperature, total precipitation, max windspeed)
- Validates schema, value ranges, null counts, and duplicate timestamps — fails loudly if any check fails
- Saves all outputs to Apache Parquet format with file size and row count logging

### Project 4 — Data Quality & Drift Monitoring
An automated watchdog system that runs after every pipeline execution and checks the output data across four dimensions. Saves a statistical baseline on first run and compares every subsequent run against it.

**Four monitoring checks:**
- **Completeness**: verifies record count is within 5% of expected 168 hourly records
- **Schema drift**: detects missing or added columns between runs using Python set operations
- **Statistical drift**: compares mean/std/min/max per column against a saved JSON baseline using Z-score method
- **Threshold alerts**: domain-specific physical bounds for Boston weather data

Generates a full health report after every run and writes all alerts to a dedicated monitor.log file.

Scheduled to run automatically every hour via scheduler.py

---

## Tech Stack

| Layer | Tools |
|---|---|
| Language | Python 3 |
| Data Processing | Pandas, NumPy, PyArrow |
| Data Ingestion | REST APIs, requests library |
| Storage Format | Apache Parquet (columnar, compressed) |
| Data Sources | Open-Meteo Forecast API + Climate API |
| Monitoring | Custom statistical drift detection (Z-score) |
| Scheduling | schedule library (Apache Airflow in production) |
| Cloud Target | AWS S3, EC2, Lambda, Airflow |
| Logging | Python logging module (INFO / WARNING / ERROR) |

---

## How to Run

Install dependencies
python3 -m pip install pandas requests pyarrow schedule

Run the full pipeline and monitoring end to end
python3 main.py

Run the scheduler which triggers the pipeline every hour automatically
python3 src/scheduler.py

---

## Project Structure
climate_pipeline/
├── src/
│   ├── ingest.py         fetch hourly weather CSV from Forecast API
│   ├── ingest_json.py    fetch 10yr climate normals JSON from Climate API
│   ├── clean.py          clean data and aggregate hourly to daily summaries
│   ├── validate.py       schema validation range checks null checks
│   ├── save.py           save validated DataFrames as Apache Parquet
│   ├── monitor.py        4-check data quality and drift monitoring
│   └── scheduler.py      runs full pipeline every hour automatically
├── data/
│   ├── raw/              raw API responses CSV and JSON gitignored
│   ├── processed/        cleaned Parquet output files gitignored
│   └── baseline/         saved baseline stats for drift comparison gitignored
├── logs/
│   ├── pipeline.log      operational pipeline log gitignored
│   └── monitor.log       dedicated data quality alert log gitignored
└── main.py               single entry point runs the entire pipeline

---

## Design Decisions

**Why Parquet over CSV?**
Parquet is columnar so downstream queries only read the columns they need. It preserves data types natively and compresses significantly better at scale. CSV is only used for raw intermediate storage where human readability matters.

**Why two separate data sources?**
Source 1 gives recent hourly forecast data useful for short-term trend analysis. Source 2 gives 10 years of historical daily normals useful for anomaly detection and seasonal modeling. Together they represent both operational and historical climate data.

**Why separate pipeline.log and monitor.log?**
Operational logs record what ran and when. Quality logs record alerts and anomalies. Separating them means an on-call engineer can check monitor.log for warnings without wading through hundreds of normal INFO lines.

**Why a JSON baseline for drift detection?**
JSON is human-readable and trivially parseable in Python. Engineers can inspect the baseline directly to understand what normal looks like for the data. In production this would live in a database or S3 with versioning.

---

## Production Roadmap

- Move storage layer from local disk to AWS S3 with date partitioning
- Replace scheduler.py with Apache Airflow DAG for production-grade orchestration
- Add SNS or PagerDuty alerting when monitoring checks fail
- Add unit tests for all transformation functions
- Add support for additional weather data sources like NOAA, ERA5, and Tomorrow.io
- Extend monitoring to track data freshness and ingestion latency

---

## Author

**Uttapreksha Patel**
M.S. Electrical and Computer Engineering — Northeastern University (May 2026)
Concentration: Machine Learning and Computer Vision | GPA: 3.9/4.0
