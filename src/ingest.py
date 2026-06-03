import requests
import pandas as pd
import os
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(
    filename="logs/pipeline.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def fetch_weather_data(city="Boston", days=7):
    """
    Fetches hourly weather data for a given city from Open-Meteo (free, no API key needed).
    Returns a pandas DataFrame.
    """
    print(f"Fetching weather data for {city}...")
    logging.info(f"Starting data ingestion for city: {city}")

    # Boston coordinates (latitude, longitude)
    lat, lon = 42.3601, -71.0589

    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={lat}&longitude={lon}"
        f"&hourly=temperature_2m,precipitation,windspeed_10m"
        f"&past_days={days}"
        f"&timezone=America/New_York"
    )

    response = requests.get(url)

    if response.status_code != 200:
        logging.error(f"Failed to fetch data. Status code: {response.status_code}")
        raise Exception(f"API call failed with status {response.status_code}")

    data = response.json()

    # Convert to DataFrame
    df = pd.DataFrame({
        "timestamp": data["hourly"]["time"],
        "temperature_c": data["hourly"]["temperature_2m"],
        "precipitation_mm": data["hourly"]["precipitation"],
        "windspeed_kmh": data["hourly"]["windspeed_10m"]
    })

    # Save raw data as CSV
    os.makedirs("data/raw", exist_ok=True)
    raw_path = f"data/raw/weather_raw_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    df.to_csv(raw_path, index=False)

    print(f"✅ Raw data saved to {raw_path} — {len(df)} rows fetched")
    logging.info(f"Raw data saved to {raw_path} with {len(df)} rows")

    return df

if __name__ == "__main__":
    df = fetch_weather_data()
    print(df.head())