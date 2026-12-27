from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "raw" / "dimuon.csv"

df = pd.read_csv(DATA_PATH)

print("\n=== DATASET OVERVIEW ===")
print(f"Number of events: {len(df):,}")
print(f"Number of columns: {len(df.columns)}")

print("\n=== FIRST FIVE EVENTS ===")
print(df.head().to_string(index=False))

print("\n=== COLUMN NAMES ===")
print(df.columns.tolist())

print("\n=== DATA TYPES ===")
print(df.dtypes)

print("\n=== MISSING VALUES ===")
print(df.isna().sum())

print("\n=== DUPLICATE RECORDS ===")
print(df.duplicated().sum())

print("\n=== STATISTICAL SUMMARY ===")
print(df[["E1", "E2", "pt1", "pt2", "M"]].describe())