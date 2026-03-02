"""
Data cleaning module for rail performance pipeline.
Converts ORR placeholder values to NaN and standardizes data types.
"""

import pandas as pd
from pathlib import Path


def clean_dataset(df, name):
    """Clean a single dataset."""
    print(f"\nCleaning {name}...")
    df_clean = df.copy()
    
    # Replace ORR placeholder values with NaN
    placeholders = ['[z]', '[x]', '[r]', '[p]']
    for placeholder in placeholders:
        df_clean = df_clean.replace(placeholder, None)
    
    # Remove note references from column names
    df_clean.columns = df_clean.columns.str.replace(r'\[note \d+\]', '', regex=True).str.strip()
    
    # Drop empty columns
    df_clean = df_clean.dropna(axis=1, how='all')
    
    # Convert percentage columns to numeric
    pct_cols = [col for col in df_clean.columns if 'percentage' in col.lower()]
    for col in pct_cols:
        df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')
    
    # Convert count columns to numeric
    count_keywords = ['number', 'total', 'count', 'stops', 'planned', 'cancelled']
    for col in df_clean.columns:
        if any(kw in col.lower() for kw in count_keywords):
            df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')
    
    print(f"Cleaned {len(df_clean)} rows")
    return df_clean


def save_to_processed(datasets):
    """Save cleaned datasets to processed directory."""
    BASE_DIR = Path(__file__).parent.parent.parent
    processed_dir = BASE_DIR / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\nSaving to {processed_dir}...")
    for name, df in datasets.items():
        filepath = processed_dir / f"{name}_clean.csv"
        df.to_csv(filepath, index=False)
        print(f"Saved {name}: {len(df)} rows")


def clean_all(datasets):
    """Clean all datasets and save to CSV."""
    print("\n" + "="*60)
    print("DATA CLEANING")
    print("="*60)
    
    cleaned = {}
    for name, df in datasets.items():
        cleaned[name] = clean_dataset(df, name)
    
    save_to_processed(cleaned)
    return cleaned


def main():
    """Run the cleaning pipeline."""
    import sys
    from pathlib import Path
    sys.path.append(str(Path(__file__).parent.parent.parent))
    
    from src.data_processing.load_data import main as load_data
    from src.data_processing.validate_data import validate_all
    
    print("="*60)
    print("RAIL PERFORMANCE PIPELINE - DATA CLEANING")
    print("="*60)
    
    # Load and clean data
    datasets = load_data()
    cleaned = clean_all(datasets)
    
    # Validate cleaned data
    print("\nValidating cleaned data...")
    validate_all(cleaned)
    
    print("\nCleaning complete. Files saved to data/processed/")
    return cleaned


if __name__ == '__main__':
    main()