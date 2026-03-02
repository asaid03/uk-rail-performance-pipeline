"""
ORR Data Loader - UK Rail Performance Pipeline

Handles loading those annoying government ODS files.
- Reads from data/raw/
- Cleans up empty rows/columns and multiple tables in one sheet 
"""

import pandas as pd
from pathlib import Path


def load_orr_file(filename, header_row=5):
    """
    Load train ORR  files and carry out some basic cleaning:
    """
    BASE_DIR = Path(__file__).parent.parent.parent
    data_path = BASE_DIR / "data" / "raw" / filename

    print(f"\n Loading {filename}...")

    try:
        df = pd.read_excel(
            data_path,
            engine="odf",
            sheet_name=2,
            header=header_row
        )

        # Drop fully empty rows/cols
        df = df.dropna(how="all").dropna(axis=1, how="all")

        # deal with multiple tables in one sheet, by cutting at the second table marker
        if "Time period" in df.columns:
            table_rows = df[df["Time period"].astype(str).str.contains("Table", case=False, na=False)]

            if not table_rows.empty:
                cut_index = table_rows.index[0]
                df = df.loc[:cut_index - 1]

        print(f"✓ Got {len(df):,} rows × {len(df.columns)} cols")
        return df

    except FileNotFoundError:
        print(f"✗ File not found: {data_path}")
        return None
    except Exception as e:
        print(f"✗ Failed to load: {e}")
        return None


def show_dataframe_info(df, dataset_name):
    """Quick overview of what's in the dataframe."""
    
    print(f"\n{'='*60}")
    print(f" {dataset_name.upper()}")
    print('='*60)
    
    print(f"\n Shape: {len(df):,} rows × {len(df.columns)} columns")
    
    print(f"\n Columns:")
    for i, col in enumerate(df.columns, 1):
        print(f"   {i}. {col}")
    
        
    # Check for missing data
    missing = df.isnull().sum()
    if missing.sum() > 0:
        print(f"\n Missing values found:")
        print(missing[missing > 0])
    else:
        print(f"\n✓ No missing values")


def main():
    """Load all three ORR data files and show what we got."""
    
    print("="*60)
    print(" UK RAIL PERFORMANCE DATA LOADER")
    print("="*60)
    
    datasets = {}
    
    # need to open each file and count rows manually 
    files_to_load = [
        ('table-3133-train-punctuality.ods', 4, 'punctuality'),
        ('table-3123-cancellations.ods', 3, 'cancellations'),
        ('table-3113-ppm.ods', 5, 'ppm')
    ]
    
    for filename, header_row, name in files_to_load:
        df = load_orr_file(filename, header_row)
        if df is not None:
            datasets[name] = df
            show_dataframe_info(df, name)
    
    # Final summary
    print(f"\n{'='*60}")
    print(" SUMMARY")
    print('='*60)
    print(f"Loaded {len(datasets)}/3 files successfully")
    
    total_records = sum(len(df) for df in datasets.values())
    print(f"Total records: {total_records:,}")
    
    for name, df in datasets.items():
        print(f"  • {name}: {len(df):,} records")
    
    print("\n✅ All done!")
    
    return datasets


if __name__ == '__main__':
    main()