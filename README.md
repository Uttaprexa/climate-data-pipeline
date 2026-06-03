# Climate & Time-Series Data Processing Pipeline

A production-style Python data pipeline that ingests real weather data from two third-party APIs, cleans and validates it, aggregates hourly records to daily summaries, saves as Apache Parquet, and runs automated data quality and drift monitoring.

Built to mirror real data engineering workflows used in climate and weather technology companies.

---

## Project

### Climate Data Pipeline
Ingests weather data from two different third-party REST APIs in two different formats (CSV and JSON), applies a full cleaning and validation pipeline, aggregates hourly data into daily summaries, and stores the output as Apache Parquet for downstream analytics.

**What it does step by step:**
- Fetches 336 hours of real Boston weather data (temperature, precipitation, windspeed) from Open-Meteo Forecast API → saves as raw CSV
- Fetches 10 years of historical climate normals from Open-Meteo Climate API → saves as raw JSON
- Cleans data: timestamp type casting, deduplication, null imputation using column means, outlier removal using physical bounds
- Aggregates 336 hourly records → 14 daily summaries (avg temperature, total precipitation, max windspeed)
- Validates schema (column presence), value ranges, null counts, and duplicate timestamps — fails loudly if checks don't pass
- Saves all outputs to Apache Parquet format with file size and row count logging

### Data Quality & Drift Monitoring
An automated watchdog system that runs after every pipeline execution and checks the output data across four dimensions. Saves a statistical baseline on first run and compares every subsequent run against it to detect drift.

**Four monitoring checks:**
- **Completeness**: verifies record count is within 5% of expected 168 hourly records — catches silent API degradation
- **Schema drift**: uses Python set operations to detect missing or added columns between runs — catches API contract changes
- **Statistical drift**: computes mean/std/min/max per column, compares against saved JSON baseline using Z-score method — catches unit changes, sensor drift, distribution shifts
- **Threshold alerts**: domain-specific physical bounds for Boston weather (temp -35°C to 42°C, precip under 100mm/hr, wind under 200km/h) — catches sensor errors and data corruption

Generates a full health report after every run and writes all alerts to a dedicated `monitor.log` file separate from the operational pipeline log.

Scheduled to run automatically every hour via `scheduler.py`.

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
| Scheduling | schedule library → Apache Airflow in production |
| Cloud Target | AWS S3, EC2, Lambda, Airflow |
| Logging | Python logging module (INFO / WARNING / ERROR) |
| Version Control | Git + GitHub |

---

## How to Run

```bash
# Install dependencies
python3 -m pip install pandas requests pyarrow schedule

# Run the full pipeline + monitoring end to end
python3 main.py

# Run the scheduler (triggers pipeline every hour automatically)
python3 src/scheduler.py
```

---

## Project Structure
climate_pipeline/
├── src/
│   ├── ingest.py            # Fetch hourly weather data (CSV) from Open-Meteo Forecast API
│   ├── ingest_json.py       # Fetch 10yr climate normals (JSON) from Open-Meteo Climate API
│   ├── clean.py             # Clean data + aggregate hourly → daily summaries
│   ├── validate.py          # Schema validation, range checks, null checks, uniqueness
│   ├── save.py              # Save validated DataFrames as Apache Parquet
│   ├── monitor.py           # 4-check data quality and statistical drift monitoring
│   └── scheduler.py         # Runs full pipeline + monitoring every hour automatically
├── data/
│   ├── raw/                 # Raw API responses — CSV and JSON (gitignored)
│   ├── processed/           # Cleaned Parquet output files (gitignored)
│   └── baseline/            # Saved baseline stats for drift comparison (gitignored)
├── logs/
│   ├── pipeline.log         # Operational pipeline log (gitignored)
│   └── monitor.log          # Dedicated data quality alert log (gitignored)
└── main.py                  # Single entry point — runs the entire pipeline

---

## Sample Output
==================================================
Climate Data Pipeline — Starting
[1/5] Ingesting hourly weather data (CSV source)...
Fetching weather data for Boston...
✅ Raw data saved to data/raw/weather_raw_*.csv — 336 rows fetched
[2/5] Cleaning hourly data...
✅ Cleaning complete!
Original rows      : 336
Duplicates removed : 0
Bad values removed : 0
Final rows         : 336
[3/5] Aggregating hourly → daily summaries...
✅ Aggregation complete! 14 daily records from 336 hourly rows
[4/5] Validating hourly data...
✅ Validation passed! 336 rows, all checks clean.
[5/5] Saving hourly data as Parquet...
✅ Saved Parquet file: data/processed/weather_processed_*.parquet
Rows    : 336
Columns : ['timestamp', 'temperature_c', 'precipitation_mm', 'windspeed_kmh']
Size    : 8.7 KB
──────────────────────────────────────────────────
Processing Source 2: Climate Normals (JSON)
──────────────────────────────────────────────────
✅ Climate normals saved — 3653 records fetched
==================================================
🔍 Data Quality & Drift Monitoring Report
Run time: 2026-05-31 23:37:17
Rows analyzed: 336
✅ Completeness OK: 336 records (expected ~168)
✅ Schema OK: All expected columns present
✅ No drift detected across all columns
✅ All values within expected thresholds
Completeness         ✅ PASSED
Schema               ✅ PASSED
Drift                ✅ PASSED
Thresholds           ✅ PASSED
✅ All checks passed — data is healthy
✅ Pipeline completed successfully!

---

## Design Decisions

**Why Parquet over CSV?**
Parquet is columnar — downstream queries only read needed columns, not the whole file. It preserves data types natively (timestamps stay as timestamps) and compresses significantly better at scale. CSV is used only for raw intermediate storage where human readability matters.

**Why two separate data sources?**
Source 1 (Forecast API) gives recent hourly data — useful for short-term trend analysis. Source 2 (Climate API) gives 10 years of historical daily normals — useful for anomaly detection and seasonal modeling. Together they represent both operational and historical climate data, mirroring real production use cases.

**Why separate pipeline.log and monitor.log?**
Operational logs record what ran and when. Quality logs record alerts and anomalies. Separating them means an on-call engineer can grep monitor.log for warnings without wading through hundreds of normal INFO lines from the pipeline.

**Why a JSON baseline for drift detection?**
JSON is human-readable and trivially parseable in Python. Engineers can inspect the baseline directly to understand what "normal" looks like for the data. In production this would live in a database or S3 with versioning.

---

## Production Roadmap

- [ ] Move storage layer from local disk to AWS S3 with date partitioning
- [ ] Replace scheduler.py with Apache Airflow DAG for production-grade orchestration
- [ ] Add SNS/PagerDuty alerting when monitoring checks fail
- [ ] Add unit tests for all transformation functions
- [ ] Add support for additional weather data sources (NOAA, ERA5, Tomorrow.io)
- [ ] Extend monitoring to track data freshness and ingestion latency

---

## Author

**Uttapreksha Patel**
M.S. Electrical and Computer Engineering — Northeastern University (May 2026)
Concentration: Machine Learning & Computer Vision | GPA: 3.9/4.0

[GitHub](https://github.com/Uttaprexa) · [LinkedIn](https://linkedin.com/in/your-linkedin-here)