"""
Pipeline Scheduler
-------------------
Runs the full pipeline + monitoring automatically every hour.
Uses Python's built-in `schedule` library — lightweight cron-like scheduling.

In production this would be replaced by Airflow, Dagster, or Argo Workflows.
This demonstrates the concept of scheduled, event-driven workflow execution.
"""

import schedule
import time
import logging
import sys
import os

# Make sure src imports work
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.ingest import fetch_weather_data
from src.clean import clean_weather_data, aggregate_to_daily
from src.validate import validate_weather_data
from src.save import save_as_parquet
from src.monitor import run_monitoring

logging.basicConfig(
    filename="logs/pipeline.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def run_full_pipeline():
    """
    Full pipeline + monitoring in one scheduled job.
    This is what would run every hour in production.
    """
    print(f"\n⏰ Scheduled run triggered")
    logging.info("Scheduled pipeline run started")

    try:
        # Pipeline
        raw_df = fetch_weather_data(city="Boston", days=7)
        clean_df = clean_weather_data()
        daily_df = aggregate_to_daily(clean_df)
        validate_weather_data(clean_df)
        save_as_parquet(clean_df)
        save_as_parquet(daily_df)

        # Monitoring
        run_monitoring(clean_df)

        logging.info("Scheduled run completed successfully")

    except Exception as e:
        print(f"❌ Scheduled run failed: {e}")
        logging.error(f"Scheduled run failed: {e}")


if __name__ == "__main__":
    # Install schedule library if needed
    import subprocess
    subprocess.run(["python3", "-m", "pip", "install", "schedule"], capture_output=True)
    import schedule

    print("=" * 55)
    print("  ⏰ Pipeline Scheduler Started")
    print("  Runs every hour automatically")
    print("  Press Ctrl+C to stop")
    print("=" * 55)

    # Run immediately on start
    run_full_pipeline()

    # Then schedule every hour
    schedule.every(1).hours.do(run_full_pipeline)

    while True:
        schedule.run_pending()
        time.sleep(60)