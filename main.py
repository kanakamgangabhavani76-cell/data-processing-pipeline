import pandas as pd
import json
import logging
import os

# Load Config
with open("config.json") as f:
    config = json.load(f)

# Logging Setup
os.makedirs("logs", exist_ok=True)
os.makedirs("data/output", exist_ok=True)

logging.basicConfig(
    filename=config["log_file"],
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
console = logging.StreamHandler()
logging.getLogger().addHandler(console)

def load_data():
    logging.info("Loading data...")
    df_csv = pd.read_csv(config["input_csv"])
    df_json = pd.read_json(config["input_json"])
    df = pd.concat([df_csv, df_json], ignore_index=True)
    logging.info(f"Loaded {len(df)} records")
    return df

def clean_data(df):
    logging.info("Cleaning data...")
    
    # Remove duplicates
    df = df.drop_duplicates()
    
    # Handle missing name
    df = df.dropna(subset=["name"])
    
    # Type conversion: age and salary to numeric, invalid becomes NaN
    df["age"] = pd.to_numeric(df["age"], errors="coerce")
    df["salary"] = pd.to_numeric(df["salary"], errors="coerce")
    
    # Fill missing values with median
    df["age"] = df["age"].fillna(df["age"].median())
    df["salary"] = df["salary"].fillna(df["salary"].median())
    
    # Convert types
    df["age"] = df["age"].astype(int)
    df["salary"] = df["salary"].astype(float)
    df["joining_date"] = pd.to_datetime(df["joining_date"], errors="coerce")
    
    # Transform: Add new column
    df["annual_salary"] = df["salary"] * 12
    df["name"] = df["name"].str.strip().str.title()
    
    logging.info(f"Cleaned data: {len(df)} records remaining")
    return df

def save_data(df):
    df.to_csv(config["output_csv"], index=False)
    df.to_json(config["output_json"], orient="records", indent=4, date_format="iso")
    logging.info("Output saved successfully")

if __name__ == "__main__":
    try:
        data = load_data()
        cleaned = clean_data(data)
        save_data(cleaned)
        print(cleaned)
        print("\nPipeline completed successfully!")
    except Exception as e:
        logging.error(f"Pipeline failed: {e}")
        print(f"Error: {e}")