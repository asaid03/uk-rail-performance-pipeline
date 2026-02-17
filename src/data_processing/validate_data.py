"""
Data validation for UK Rail Performance Pipeline
Quick checks to catch obvious data issues.
"""

import pandas as pd


def validate_dataset(df, name):
    """Run basic validation checks on a dataset."""
    print(f"\n Validating {name}...")
    issues = []
    
    # Basic checks
    if len(df) == 0:
        issues.append("Dataset is empty")
        return {"status": "FAIL", "issues": issues}
    
    # Check for completely empty rows/columns
    empty_rows = df.isnull().all(axis=1).sum() 
    empty_cols = df.isnull().all(axis=0).sum()
    
    if empty_rows > 0:
        issues.append(f"{empty_rows} empty rows")
    if empty_cols > 0:
        issues.append(f"{empty_cols} empty columns")
    
    # Check percentage columns are 0-100
    pct_cols = [col for col in df.columns if 'percentage' in col.lower()]
    for col in pct_cols:
        numeric_vals = pd.to_numeric(df[col], errors='coerce').dropna()
        if len(numeric_vals) > 0:
            if numeric_vals.min() < 0 or numeric_vals.max() > 100:
                issues.append(f"{col} has values outside 0-100 range")
    
    # Report
    if issues:
        print(f"Found {len(issues)} issues:")
        for issue in issues:
            print(f" • {issue}")
        return {"status": "WARNING", "issues": issues}
    else:
        print(f"   ✅ All checks passed ({len(df):,} rows)")
        return {"status": "PASS", "issues": []}


def validate_all(datasets):
    """Validate all datasets and return reports."""
    print(" = ") 
    print("🔍 DATA VALIDATION")

    reports = {}
    for name, df in datasets.items():
        reports[name] = validate_dataset(df, name)
    
    # Summary
    passed = sum(1 for r in reports.values() if r['status'] == 'PASS')
    print(f"\n✅ {passed}/{len(reports)} datasets passed validation")
    
    return reports


def main():
    """Load data and validate it."""
    import sys
    from pathlib import Path
    sys.path.append(str(Path(__file__).parent.parent.parent))
    
    from src.data_processing.load_data import main as load_data
    
    datasets = load_data()
    reports = validate_all(datasets)
    return reports


if __name__ == '__main__':
    main()