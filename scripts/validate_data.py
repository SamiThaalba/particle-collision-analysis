from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "raw" / "dimuon.csv"

df = pd.read_csv(DATA_PATH)

print("=== STRUCTURAL VALIDATION ===")

print("Expected dataset size:", df.shape == (100000, 21))
print("Missing values:", df.isna().sum().sum())
print("Duplicate records:", df.duplicated().sum())

numeric_data = df.select_dtypes(include="number")

print("Infinite values:", np.isinf(numeric_data).sum().sum())


print("\n=== PHYSICAL VALIDATION ===")

invalid_charges = (
    ~df["Q1"].isin([-1, 1])
    | ~df["Q2"].isin([-1, 1])
    | (df["Q1"] * df["Q2"] != -1)
)

invalid_types = (
    ~df["type1"].isin(["G", "T"])
    | ~df["type2"].isin(["G", "T"])
)

no_global_muon = (
    (df["type1"] != "G")
    & (df["type2"] != "G")
)

invalid_eta = (
    (df["eta1"].abs() >= 2.4)
    | (df["eta2"].abs() >= 2.4)
)

invalid_mass = (
    (df["M"] <= 0.3)
    | (df["M"] >= 300)
)

invalid_energy = (
    (df["E1"] <= 0)
    | (df["E2"] <= 0)
)

invalid_pt = (
    (df["pt1"] < 0)
    | (df["pt2"] < 0)
)

print("Invalid charges:", invalid_charges.sum())
print("Invalid muon types:", invalid_types.sum())
print("Missing global muon:", no_global_muon.sum())
print("Invalid pseudorapidity:", invalid_eta.sum())
print("Invalid invariant mass:", invalid_mass.sum())
print("Invalid energy:", invalid_energy.sum())
print("Invalid transverse momentum:", invalid_pt.sum())


print("\n=== EVENT IDENTIFIERS ===")

print(
    "Repeated Run/Event combinations:",
    df.duplicated(subset=["Run", "Event"]).sum()
)