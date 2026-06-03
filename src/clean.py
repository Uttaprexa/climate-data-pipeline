import pandas as pd
import os
import logging
import glob

logging.basicConfig(
    filename="logs/pipeline.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def clean_weather_data(raw_folder="data/raw"):
    """
    Reads the latest raw CSV, cleans it, and returns a cleaned DataFrame.
    Cleaning steps:
    - Parse timestamps properly
    - Drop duplicate rows
    - Fill missing values
    - Remove physically impossible values
    """

    # Find the latest raw CSV file
    files = glob.glob(f"{raw_folder}/*.csv")
    if not files:
        raise FileNotFoundError("No raw CSV files found in data/raw/")
    
    latest_file = max(files, key=os.path.getctime)
    print(f"Cleaning file: {latest_file}")
    logging.info(f"Cleaning file: {latest_file}")

    df = pd.read_csv(latest_file)
    original_len = len(df)

    # Step 1: Parse timestamp column as actual datetime
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    # Step 2: Drop duplicate rows
    df = df.drop_duplicates()
    dupes_removed = original_len - len(df)

    # Step 3: Fill missing values with column average
    for col in ["temperature_c", "precipitation_mm", "windspeed_kmh"]:
        missing = df[col].isnull().sum()
        if missing > 0:
            df[col] = df[col].fillna(df[col].mean())
            print(f"⚠️  Filled {missing} missing values in '{col}' with mean")
            logging.warning(f"Filled {missing} missing values in '{col}'")

    # Step 4: Remove physically impossible values
    # Temperature on Earth is between -90°C and +60°C
    # Precipitation can't be negative
    # Windspeed can't be negative
    before = len(df)
    df = df[df["temperature_c"].between(-90, 60)]
    df = df[df["precipitation_mm"] >= 0]
    df = df[df["windspeed_kmh"] >= 0]
    bad_rows = before - len(df)

    # Summary
    print(f"✅ Cleaning complete!")
    print(f"   Original rows  : {original_len}")
    print(f"   Duplicates removed : {dupes_removed}")
    print(f"   Bad values removed : {bad_rows}")
    print(f"   Final rows     : {len(df)}")

    logging.info(f"Cleaning done. Original: {original_len}, Final: {len(df)}")

    return df

def aggregate_to_daily(df):
    """
    Rolls up hourly data into daily summaries.
    - Average temperature per day
    - Total precipitation per day
    - Max windspeed per day
    """
    print("Aggregating hourly data to daily summaries...")

    df["date"] = df["timestamp"].dt.date

    daily_df = df.groupby("date").agg(
        avg_temperature_c=("temperature_c", "mean"),
        total_precipitation_mm=("precipitation_mm", "sum"),
        max_windspeed_kmh=("windspeed_kmh", "max")
    ).reset_index()

    daily_df["avg_temperature_c"] = daily_df["avg_temperature_c"].round(2)
    daily_df["total_precipitation_mm"] = daily_df["total_precipitation_mm"].round(2)
    daily_df["max_windspeed_kmh"] = daily_df["max_windspeed_kmh"].round(2)

    print(f"✅ Aggregation complete! {len(daily_df)} daily records from {len(df)} hourly rows")
    logging.info(f"Aggregated {len(df)} hourly rows into {len(daily_df)} daily records")

    return daily_df

if __name__ == "__main__":
    df = clean_weather_data()
    print("\nSample cleaned data:")
    print(df.head())
    print(f"\nData types:\n{df.dtypes}")