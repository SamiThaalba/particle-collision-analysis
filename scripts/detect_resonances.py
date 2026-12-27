from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = (
    PROJECT_ROOT / "data" / "processed" / "dimuon_enriched.csv"
)

df = pd.read_csv(DATA_PATH)

mass = df["M"].to_numpy()


def estimate_peak(
    name,
    reference_mass,
    lower,
    upper,
    bins
):

    counts, edges = np.histogram(mass, bins=bins)

    centers = (edges[:-1] + edges[1:]) / 2

    mask = (
        (centers >= lower)
        & (centers <= upper)
    )

    region_counts = counts[mask]
    region_centers = centers[mask]

    if len(region_counts) == 0 or region_counts.sum() == 0:
        raise ValueError(f"No events found for {name}")

    peak_index = np.argmax(region_counts)

    estimated_mass = region_centers[peak_index]

    absolute_error = abs(
        estimated_mass - reference_mass
    )

    percentage_error = (
        absolute_error / reference_mass
    ) * 100

    return {
        "particle": name,
        "reference_mass": reference_mass,
        "estimated_mass": estimated_mass,
        "peak_bin_count": region_counts[peak_index],
        "absolute_difference": absolute_error,
        "percentage_difference": percentage_error
    }


low_mass_bins = np.linspace(2, 12, 201)

z_mass_bins = np.arange(70, 110.5, 0.5)


results = [
    estimate_peak(
        "J/psi", 3.097, 2.8, 3.4, low_mass_bins
    ),
    estimate_peak(
        "Upsilon", 9.460, 9.0, 9.8, low_mass_bins
    ),
    estimate_peak(
        "Z boson", 91.188, 80, 100, z_mass_bins
    )
]

results_df = pd.DataFrame(results)

print("=== RESONANCE PEAK ESTIMATION ===")

print(results_df.round(4).to_string(index=False))

output_path = PROJECT_ROOT / "reports" / "resonance_results.csv"

results_df.to_csv(output_path, index=False)

print(f"\nResults saved to: {output_path}")