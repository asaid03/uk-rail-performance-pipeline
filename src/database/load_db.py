"""
Load cleaned CSV data into database.
"""

import sqlite3
import pandas as pd
from pathlib import Path


def get_db_path():
    BASE_DIR = Path(__file__).parent.parent.parent
    return BASE_DIR / "data" / "rail_performance.db"


def load_csv_to_table(csv_filename, table_name):
    """Load a CSV file into a database table."""
    # Get paths
    BASE_DIR = Path(__file__).parent.parent.parent
    csv_path = BASE_DIR / "data" / "processed" / csv_filename
    
    # Read CSV
    df = pd.read_csv(csv_path)
    
    # Clean column names for database
    # Replace spaces and special chars with underscores
    df.columns = (df.columns
                  .str.lower()
                  .str.replace(' ', '_')
                  .str.replace('(', '')
                  .str.replace(')', '')
                  .str.replace(',', '')
                  .str.replace('__', '_'))
    
    # Load into database
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    df.to_sql(table_name, conn, if_exists='replace', index=False)
    conn.close()
    
    print(f"Loaded {len(df)} rows into {table_name}")
    return len(df)


def main():
    print("Loading data into database...")
    
    # Load all three tables
    punct_rows = load_csv_to_table("punctuality_clean.csv", "punctuality")
    cancel_rows = load_csv_to_table("cancellations_clean.csv", "cancellations")
    ppm_rows = load_csv_to_table("ppm_clean.csv", "ppm")
    
    print(f"\nTotal: {punct_rows + cancel_rows + ppm_rows} rows loaded")


if __name__ == '__main__':
    main()