import pandas as pd
import logging

logging.basicConfig(
    filename="logs/pipeline.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def validate_weather_data(df):
    """
    Validates the cleaned DataFrame.
    Checks: required columns, no nulls, value ranges, no duplicate timestamps.
    Returns True if valid, raises Exception if not.
    """
    print("Validating data...")
    errors = []

    # Check 1: Required columns exist
    required_cols = ["timestamp", "temperature_c", "precipitation_mm", "windspeed_kmh"]
    for col in required_cols:
        if col not in df.columns:
            errors.append(f"Missing required column: {col}")

    # Check 2: No null values
    nulls = df.isnull().sum()
    for col, count in nulls.items():
        if count > 0:
            errors.append(f"Column '{col}' has {count} null values")

    # Check 3: Value ranges make sense
    if not df["temperature_c"].between(-90, 60).all():
        errors.append("Temperature values out of valid range (-90 to 60°C)")

    if (df["precipitation_mm"] < 0).any():
        errors.append("Negative precipitation values found")

    if (df["windspeed_kmh"] < 0).any():
        errors.append("Negative windspeed values found")

    # Check 4: No duplicate timestamps
    dupes = df["timestamp"].duplicated().sum()
    if dupes > 0:
        errors.append(f"{dupes} duplicate timestamps found")

    # Check 5: Enough rows of data
    if len(df) < 10:
        errors.append(f"Too few rows: only {len(df)} rows found")

    # Report
    if errors:
        for e in errors:
            logging.error(f"Validation error: {e}")
            print(f"❌ {e}")
        raise ValueError("Validation failed! See above errors.")
    else:
        print(f"✅ Validation passed! {len(df)} rows, all checks clean.")
        logging.info(f"Validation passed for {len(df)} rows")
        return True

if __name__ == "__main__":
    # Quick test with dummy bad data to show validation catching errors
    import pandas as pd
    from clean import clean_weather_data
    df = clean_weather_data()
    validate_weather_data(df)