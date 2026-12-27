from pathlib import Path

import pandas as pd

from particle_analysis.physics import enrich_events

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "raw" / "dimuon.csv"

df = enrich_events(pd.read_csv(DATA_PATH))
negative_mass_squared = df["negative_mass_squared"]

# 5. Display results

print("=== PHYSICS VERIFICATION ===")

print("Negative mass squared:", negative_mass_squared.sum())

print("\n=== CALCULATED VS ORIGINAL ===")

print(
    df[
        [
            "pt1",
            "calculated_pt1",
            "pt2",
            "calculated_pt2",
            "M",
            "calculated_M"
        ]
    ].head().to_string(index=False)
)

print("\n=== ERROR STATISTICS ===")

print(
    df[["pt1_error", "pt2_error", "mass_error"]]
    .describe(percentiles=[0.5, 0.95, 0.99])
)

# 6. Investigate transverse momentum discrepancies

print("\n=== TOP 5 PT1 DISCREPANCIES ===")

print(
    df.nlargest(5, "pt1_error")[
        [
            "Run", "Event", "type1", "E1",
            "px1", "py1", "pz1",
            "pt1", "calculated_pt1", "pt1_error"
        ]
    ].to_string(index=False)
)


print("\n=== TOP 5 PT2 DISCREPANCIES ===")

print(
    df.nlargest(5, "pt2_error")[
        [
            "Run", "Event", "type2", "E2",
            "px2", "py2", "pz2",
            "pt2", "calculated_pt2", "pt2_error"
        ]
    ].to_string(index=False)
)


# 7. Investigate negative mass squared

print("\n=== NEGATIVE MASS SQUARED EVENT ===")

print(
    df.loc[negative_mass_squared, [
        "Run", "Event",
        "E1", "px1", "py1", "pz1",
        "E2", "px2", "py2", "pz2",
        "M", "mass_squared"
    ]].to_string(index=False)
)


# 8. Count discrepancies at different tolerances

print("\n=== ERROR THRESHOLD ANALYSIS ===")

thresholds = [0.001, 0.01, 0.1, 1.0, 10.0]

for threshold in thresholds:

    print(f"\nTolerance: {threshold} GeV")

    for column in ["pt1_error", "pt2_error", "mass_error"]:

        count = (df[column] > threshold).sum()

        percentage = count / df[column].notna().sum() * 100

        print(f"{column}: {count:,} ({percentage:.4f}%)")

# 9. Compare discrepancies by muon type

print("\n=== MUON 1 DISCREPANCIES BY TYPE ===")

print(
    df.groupby("type1")["pt1_discrepancy"]
    .agg(["count", "sum", "mean"])
)

print("\n=== MUON 2 DISCREPANCIES BY TYPE ===")

print(
    df.groupby("type2")["pt2_discrepancy"]
    .agg(["count", "sum", "mean"])
)

# 10. Create an overall data-quality flag

flagged_events = df[df["has_discrepancy"]]

print("\n=== OVERALL DATA QUALITY ===")

print(f"Total events: {len(df):,}")

print(f"Flagged events: {len(flagged_events):,}")

print(
    f"Unflagged events: {len(df) - len(flagged_events):,}"
)

print(
    f"Flagged percentage: "
    f"{len(flagged_events) / len(df) * 100:.4f}%"
)

# 11. Export processed datasets

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df.to_csv(
    OUTPUT_DIR / "dimuon_enriched.csv",
    index=False
)

flagged_events.to_csv(
    OUTPUT_DIR / "flagged_events.csv",
    index=False
)

print("\n=== EXPORT COMPLETED ===")

print("Saved enriched dataset.")
print("Saved flagged events.")
