from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = (
    PROJECT_ROOT / "data" / "processed" / "dimuon_enriched.csv"
)

df = pd.read_csv(DATA_PATH)

unflagged = df.loc[~df["has_discrepancy"]]

datasets = {
    "Original": df["M"],
    "Reconstructed": df["calculated_M"].dropna(),
    "Unflagged": unflagged["M"],
    "Unflagged reconstructed": (
        unflagged["calculated_M"].dropna()
    )
}

resonances = [
    ("J/psi", 3.097, 2.8, 3.4, np.linspace(2, 12, 201)),
    ("Upsilon", 9.460, 9.0, 9.8, np.linspace(2, 12, 201)),
    ("Z boson", 91.188, 80, 100, np.arange(70, 110.5, 0.5))
]

results = []

for dataset_name, masses in datasets.items():

    for particle, reference, lower, upper, bins in resonances:

        counts, edges = np.histogram(masses, bins=bins)

        centers = (edges[:-1] + edges[1:]) / 2

        mask = (
            (centers >= lower)
            & (centers <= upper)
        )

        region_counts = counts[mask]
        region_centers = centers[mask]

        if len(region_counts) == 0 or region_counts.sum() == 0:
            continue

        peak_index = np.argmax(region_counts)

        estimated_mass = region_centers[peak_index]

        peak_count = region_counts[peak_index]

        results.append({
            "dataset": dataset_name,
            "events": len(masses),
            "particle": particle,
            "estimated_mass": estimated_mass,
            "absolute_difference": abs(
                estimated_mass - reference
            ),
            "peak_count": peak_count,
            "peak_fraction_percent": (
                peak_count / len(masses) * 100
            )
        })


results_df = pd.DataFrame(results)

print("=== RESONANCE ROBUSTNESS ANALYSIS ===")

print(results_df.round(4).to_string(index=False))

print("\n=== ESTIMATED MASS COMPARISON ===")

print(
    results_df.pivot(
        index="particle",
        columns="dataset",
        values="estimated_mass"
    )
)

output_path = (
    PROJECT_ROOT / "reports" / "resonance_comparison.csv"
)

results_df.to_csv(output_path, index=False)

print(f"\nResults saved to: {output_path}")