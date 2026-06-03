# Climate & Time-Series Data Processing Pipeline

A production-style Python data pipeline that ingests real weather data from multiple third-party APIs, cleans and validates it, aggregates to daily summaries, saves as Parquet, and runs automated data quality and drift monitoring.

## Tech Stack
Python, Pandas, PyArrow, REST APIs, Apache Parquet, AWS (production target), Apache Airflow (production target)

## How to Run
python3 -m pip install pandas requests pyarrow schedule
python3 main.py

## Author
Uttapreksha Patel — M.S. ECE, Northeastern University
