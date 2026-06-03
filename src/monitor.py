"""
Data Quality & Drift Monitoring
--------------------------------
Runs automated checks on incoming pipeline data:
  1. Completeness  — are all expected records present?
  2. Schema drift  — did columns change between runs?
  3. Statistical drift — did value distributions shift significantly?
  4. Threshold alerts — are values outside physical bounds?

Saves a baseline on first run, compares against it on every subsequent run.
"""

import pandas as pd
import numpy as np
import json
import os
import logging
from datetime import datetime

# Separate log file just for monitoring
monitor_logger = logging.getLogger("monitor")
monitor_logger.setLevel(logging.INFO)
handler = logging.FileHandler("logs/monitor.log")
handler.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
monitor_logger.addHandler(handler)

BASELINE_PATH = "data/baseline/baseline_stats.json"

# ── 1. COMPLETENESS CHECK ─────────────────────────────────────────────────────

def check_completeness(df, expected_hours=168):
    """
    Checks if we received roughly the expected number of records.
    7 days × 24 hours = 168 expected hourly records.
    Allows 5% tolerance for API gaps.
    """
    print("\n📋 Running Completeness Check...")
    actual = len(df)
    tolerance = 0.05
    minimum = int(expected_hours * (1 - tolerance))

    missing_timestamps = df["timestamp"].isnull().sum()

    if actual < minimum:
        msg = f"⚠️  ALERT: Only {actual} records found, expected ~{expected_hours} (min {minimum})"
        print(msg)
        monitor_logger.warning(msg)
    else:
        msg = f"✅ Completeness OK: {actual} records (expected ~{expected_hours})"
        print(msg)
        monitor_logger.info(msg)

    if missing_timestamps > 0:
        msg = f"⚠️  ALERT: {missing_timestamps} null timestamps detected"
        print(msg)
        monitor_logger.warning(msg)
    else:
        monitor_logger.info("Timestamp completeness OK — no nulls")

    return actual >= minimum


# ── 2. SCHEMA DRIFT CHECK ─────────────────────────────────────────────────────

def check_schema_drift(df, expected_columns=None):
    """
    Checks if the DataFrame columns match what we expect.
    Catches cases where an API changes its response format.
    """
    print("\n🏗️  Running Schema Drift Check...")

    if expected_columns is None:
        expected_columns = {"timestamp", "temperature_c", "precipitation_mm", "windspeed_kmh"}

    actual_columns = set(df.columns)

    missing_cols = expected_columns - actual_columns
    extra_cols = actual_columns - expected_columns

    if missing_cols:
        msg = f"⚠️  ALERT: Missing columns: {missing_cols}"
        print(msg)
        monitor_logger.warning(msg)
    else:
        print("✅ Schema OK: All expected columns present")
        monitor_logger.info("Schema check passed — no missing columns")

    if extra_cols:
        msg = f"ℹ️  New columns detected (not necessarily bad): {extra_cols}"
        print(msg)
        monitor_logger.info(msg)

    return len(missing_cols) == 0


# ── 3. STATISTICAL DRIFT CHECK ────────────────────────────────────────────────

def compute_stats(df):
    """
    Computes basic statistics for each numeric column.
    Mean, std, min, max — our baseline fingerprint.
    """
    stats = {}
    numeric_cols = ["temperature_c", "precipitation_mm", "windspeed_kmh"]
    for col in numeric_cols:
        if col in df.columns:
            stats[col] = {
                "mean": round(float(df[col].mean()), 4),
                "std":  round(float(df[col].std()), 4),
                "min":  round(float(df[col].min()), 4),
                "max":  round(float(df[col].max()), 4)
            }
    return stats


def save_baseline(stats):
    """Saves current stats as the baseline for future comparisons."""
    os.makedirs("data/baseline", exist_ok=True)
    with open(BASELINE_PATH, "w") as f:
        json.dump({"saved_at": str(datetime.now()), "stats": stats}, f, indent=2)
    print(f"💾 Baseline saved to {BASELINE_PATH}")
    monitor_logger.info(f"Baseline saved: {stats}")


def load_baseline():
    """Loads the previously saved baseline stats."""
    if not os.path.exists(BASELINE_PATH):
        return None
    with open(BASELINE_PATH, "r") as f:
        data = json.load(f)
    return data["stats"]


def check_statistical_drift(df, threshold=0.5):
    """
    Compares current run's stats against saved baseline.
    Flags if mean shifts by more than `threshold` standard deviations.
    This is a simplified Z-score drift check.

    threshold=0.5 means: alert if mean shifts by more than half a std deviation.
    """
    print("\n📊 Running Statistical Drift Check...")

    current_stats = compute_stats(df)
    baseline_stats = load_baseline()

    if baseline_stats is None:
        print("ℹ️  No baseline found — saving current run as baseline")
        save_baseline(current_stats)
        monitor_logger.info("First run — baseline established")
        return True

    drift_detected = False

    for col, curr in current_stats.items():
        if col not in baseline_stats:
            continue

        base = baseline_stats[col]
        base_std = base["std"] if base["std"] > 0 else 1  # avoid divide by zero

        mean_shift = abs(curr["mean"] - base["mean"]) / base_std

        if mean_shift > threshold:
            msg = (f"⚠️  DRIFT ALERT [{col}]: mean shifted by {mean_shift:.2f} std deviations "
                   f"(baseline mean: {base['mean']}, current mean: {curr['mean']})")
            print(msg)
            monitor_logger.warning(msg)
            drift_detected = True
        else:
            print(f"✅ No drift [{col}]: mean shift = {mean_shift:.2f} std dev (within threshold)")
            monitor_logger.info(f"No drift in {col}: shift={mean_shift:.2f}")

    # Update baseline with current stats for next run
    save_baseline(current_stats)
    return not drift_detected


# ── 4. THRESHOLD ALERT CHECK ──────────────────────────────────────────────────

def check_thresholds(df):
    """
    Checks for anomalous values that exceed physical or business thresholds.
    These are hard limits — values that should never appear in clean data.
    """
    print("\n🚨 Running Threshold Alert Check...")
    alerts = []

    # Boston-specific reasonable ranges
    if (df["temperature_c"] > 42).any():
        alerts.append("Temperature exceeds 42°C — hottest ever recorded in Boston region")

    if (df["temperature_c"] < -35).any():
        alerts.append("Temperature below -35°C — unusually extreme for Boston")

    if (df["precipitation_mm"] > 100).any():
        alerts.append("Precipitation exceeds 100mm/hr — likely sensor error")

    if (df["windspeed_kmh"] > 200).any():
        alerts.append("Windspeed exceeds 200 km/h — hurricane-level, verify source")

    if alerts:
        for alert in alerts:
            print(f"⚠️  THRESHOLD ALERT: {alert}")
            monitor_logger.warning(f"Threshold alert: {alert}")
    else:
        print("✅ All values within expected thresholds")
        monitor_logger.info("Threshold check passed")

    return len(alerts) == 0


# ── 5. FULL MONITORING REPORT ─────────────────────────────────────────────────

def run_monitoring(df):
    """
    Runs all four checks and prints a full monitoring report.
    Returns True if everything passed, False if any alerts fired.
    """
    print("\n" + "=" * 55)
    print("  🔍 Data Quality & Drift Monitoring Report")
    print(f"  Run time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Rows analyzed: {len(df)}")
    print("=" * 55)

    monitor_logger.info(f"Monitoring run started — {len(df)} rows")

    results = {
        "completeness":  check_completeness(df),
        "schema":        check_schema_drift(df),
        "drift":         check_statistical_drift(df),
        "thresholds":    check_thresholds(df)
    }

    passed = all(results.values())

    print("\n" + "─" * 55)
    print("  SUMMARY")
    print("─" * 55)
    for check, result in results.items():
        status = "✅ PASSED" if result else "⚠️  ALERTS FIRED"
        print(f"  {check.capitalize():<20} {status}")

    print("─" * 55)
    if passed:
        print("  ✅ All checks passed — data is healthy")
        monitor_logger.info("All monitoring checks passed")
    else:
        print("  ⚠️  Some checks fired alerts — review monitor.log")
        monitor_logger.warning("Monitoring completed with alerts")
    print("=" * 55)

    return passed


if __name__ == "__main__":
    from clean import clean_weather_data
    df = clean_weather_data()
    run_monitoring(df)