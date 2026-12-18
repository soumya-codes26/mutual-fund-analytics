import pandas as pd
from pathlib import Path

# Folder path - Data/raw
raw_path = Path("Data/raw")

# Raw folder lo unna anni xlsx files
files = sorted(raw_path.glob("*.xlsx"))
print(f"Total files found: {len(files)}\n")

for f in files:
    print("="*60)
    print(f"File: {f.name}")
    df = pd.read_excel(f)
    print(f"Shape (rows, cols): {df.shape}")
    print(f"Columns: {list(df.columns)}")
    print("Data types:")
    print(df.dtypes)
    print("\nFirst 5 rows:")
    print(df.head())
    print("\nMissing values:")
    print(df.isnull().sum())
    print("\n")