"""
Climate & Time-Series Data Processing Pipeline
-----------------------------------------------
Ingests from TWO third-party sources:
  Source 1: Open-Meteo Forecast API  → hourly CSV
  Source 2: Open-Meteo Climate API   → daily JSON (climate normals)

Pipeline steps:
  1. Ingest  — fetch raw data from both sources
  2. Clean   — remove duplicates, fix types, fill gaps
  3. Aggregate — roll up hourly → daily summaries
  4. Validate — check schema, ranges, nulls
  5. Save    — store both as Parquet for downstream use

Author: Uttapreksha Patel
"""

import logging
import pandas as pd
import os
from src.ingest import fetch_weather_data
from src.ingest_json import fetch_climate_normals
from src.clean import clean_weather_data, aggregate_to_daily
from src.validate import validate_weather_data
from src.save import save_as_parquet

logging.basicConfig(
    filename="logs/pipeline.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def run_pipeline():
    print("=" * 55)
    print("  Climate Data Pipeline — Starting")
    print("=" * 55)

    try:
        # ── SOURCE 1: Hourly forecast data (CSV) ──────────────
        print("\n[1/5] Ingesting hourly weather data (CSV source)...")
        raw_df = fetch_weather_data(city="Boston", days=7)

        print("\n[2/5] Cleaning hourly data...")
        clean_df = clean_weather_data()

        print("\n[3/5] Aggregating hourly → daily summaries...")
        daily_df = aggregate_to_daily(clean_df)

        print("\n[4/5] Validating hourly data...")
        validate_weather_data(clean_df)

        print("\n[5/5] Saving hourly data as Parquet...")
        hourly_path = save_as_parquet(clean_df)

        # ── SOURCE 2: Climate normals (JSON) ──────────────────
        print("\n" + "─" * 55)
        print("  Processing Source 2: Climate Normals (JSON)")
        print("─" * 55)

        print("\n[1/3] Ingesting climate normals (JSON source)...")
        normals_df = fetch_climate_normals(city="Boston")

        print("\n[2/3] Saving daily aggregated forecast...")
        daily_path = save_as_parquet(daily_df)

        print("\n[3/3] Saving climate normals as Parquet...")
        normals_path = save_as_parquet(normals_df)

        # ── MONITORING ────────────────────────────────────────
        print("\n" + "─" * 55)
        print("  Running Monitoring on Latest Data")
        print("─" * 55)
        from src.monitor import run_monitoring
        run_monitoring(clean_df)

        # ── Summary ───────────────────────────────────────────
        print("\n" + "=" * 55)
        print("  ✅ Pipeline completed successfully!")
        print(f"  Hourly data  : {hourly_path}")
        print(f"  Daily summary: {daily_path}")
        print(f"  Normals data : {normals_path}")
        print("=" * 55)

        logging.info("Full pipeline completed successfully — both sources processed")

    except Exception as e:
        print(f"\n❌ Pipeline failed: {e}")
        logging.error(f"Pipeline failed: {e}")
        raise

if __name__ == "__main__":
    run_pipeline()