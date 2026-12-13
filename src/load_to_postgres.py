
import pandas as pd
from sqlalchemy import create_engine, URL
from pathlib import Path
from getpass import getpass

# Project directory
BASE_DIR = Path(__file__).resolve().parents[1]

# CSV file path
csv_path = BASE_DIR / "data" / "processed" / "netflix_cleaned.csv"

# Read cleaned dataset
df = pd.read_csv(csv_path)

# Rename cast column to match PostgreSQL table
df.rename(columns={"cast": "cast_members"})

# Convert date_added into datetime
df["date_added"] = pd.to_datetime(
    df["date_added"], errors="coerce"
)

print("Dataset loaded successfully!")
print("Total records:", len(df))

# Get PostgreSQL password securely
password = getpass("Enter PostgreSQL password: ")

# Create database connection
connection_url = URL.create(
    drivername="postgresql+psycopg2",
    username="postgres",
    password=password,
    host="localhost",
    port=5432,
    database="streamlytics"
)

engine = create_engine(connection_url)

# Import data into PostgreSQL
df.to_sql(
    "netflix_titles",
    engine,
    if_exists="append",
    index=False
)

print("Netflix dataset imported successfully!")

# Verify imported records
with engine.connect() as connection:
    result = connection.exec_driver_sql(
        "SELECT COUNT(*) FROM netflix_titles"
    )
    print("Records in PostgreSQL:", result.scalar())

engine.dispose()
