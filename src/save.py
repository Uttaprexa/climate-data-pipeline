import os
import logging
import pandas as pd
from datetime import datetime

logging.basicConfig(
    filename="logs/pipeline.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def save_as_parquet(df, output_folder="data/processed"):
    """
    Saves the cleaned, validated DataFrame as a Parquet file.
    Parquet is a compressed, column-based format used in production data systems.
    """
    os.makedirs(output_folder, exist_ok=True)

    filename = f"weather_processed_{datetime.now().strftime('%Y%m%d_%H%M%S')}.parquet"
    output_path = os.path.join(output_folder, filename)

    df.to_parquet(output_path, index=False)

    size_kb = os.path.getsize(output_path) / 1024
    print(f"✅ Saved Parquet file: {output_path}")
    print(f"   Rows    : {len(df)}")
    print(f"   Columns : {list(df.columns)}")
    print(f"   Size    : {size_kb:.1f} KB")
    logging.info(f"Saved Parquet: {output_path} | Rows: {len(df)} | Size: {size_kb:.1f} KB")

    return output_path

if __name__ == "__main__":
    from clean import clean_weather_data
    df = clean_weather_data()
    save_as_parquet(df)