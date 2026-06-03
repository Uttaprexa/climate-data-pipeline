import requests
import pandas as pd
import os
import logging
from datetime import datetime

logging.basicConfig(
    filename="logs/pipeline.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def fetch_climate_normals(city="Boston"):
    """
    Fetches climate normals (long-term monthly averages) for Boston
    from Open-Meteo Climate API in JSON format.
    This is a SECOND third-party source, different from the hourly forecast.
    Returns a pandas DataFrame.
    """
    print(f"Fetching climate normals (JSON) for {city}...")
    logging.info(f"Starting JSON ingestion for climate normals: {city}")

    lat, lon = 42.3601, -71.0589

    url = (
        f"https://climate-api.open-meteo.com/v1/climate?"
        f"latitude={lat}&longitude={lon}"
        f"&start_date=2000-01-01&end_date=2009-12-31"
        f"&models=EC_Earth3P_HR"
        f"&daily=temperature_2m_mean,precipitation_sum,windspeed_10m_mean"
    )

    response = requests.get(url)

    if response.status_code != 200:
        logging.error(f"Climate normals API failed: {response.status_code}")
        raise Exception(f"API call failed with status {response.status_code}")

    # This comes back as raw JSON — different from the CSV source
    data = response.json()

    df = pd.DataFrame({
        "date": data["daily"]["time"],
        "avg_temperature_c": data["daily"]["temperature_2m_mean"],
        "total_precipitation_mm": data["daily"]["precipitation_sum"],
        "avg_windspeed_kmh": data["daily"]["windspeed_10m_mean"]
    })

    # Parse date column
    df["date"] = pd.to_datetime(df["date"])

    # Fill any nulls with column mean
    for col in ["avg_temperature_c", "total_precipitation_mm", "avg_windspeed_kmh"]:
        missing = df[col].isnull().sum()
        if missing > 0:
            df[col] = df[col].fillna(df[col].mean())
            print(f"⚠️  Filled {missing} missing values in '{col}'")

    # Save raw JSON response to disk
    os.makedirs("data/raw", exist_ok=True)
    import json
    raw_json_path = f"data/raw/climate_normals_raw_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(raw_json_path, "w") as f:
        json.dump(data, f, indent=2)

    print(f"✅ Climate normals saved to {raw_json_path} — {len(df)} records")
    logging.info(f"Climate normals JSON saved: {raw_json_path} | Rows: {len(df)}")

    return df

if __name__ == "__main__":
    df = fetch_climate_normals()
    print(df.head())
    print(f"\nShape: {df.shape}")
    print(f"\nData types:\n{df.dtypes}")