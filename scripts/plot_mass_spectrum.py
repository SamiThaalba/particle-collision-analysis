from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = (
    PROJECT_ROOT / "data" / "processed" / "dimuon_enriched.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "reports" / "figures"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA_PATH)

mass = df["M"]

fig, axes = plt.subplots(
    3, 1,
    figsize=(12, 11),
    layout="constrained"
)


# 1. Full invariant mass spectrum

axes[0].hist(
    mass,
    bins=np.arange(0, 300.5, 0.5),
    histtype="step",
    linewidth=1.5,
    color="royalblue"
)

axes[0].set_yscale("log")
axes[0].set_title("Full Dimuon Invariant Mass Spectrum")
axes[0].set_xlabel("Invariant Mass (GeV)")
axes[0].set_ylabel("Events / 0.5 GeV")
axes[0].grid(alpha=0.2)


# 2. Low-mass resonance region

axes[1].hist(
    mass,
    bins=np.linspace(2, 12, 201),
    color="royalblue",
    alpha=0.8
)

axes[1].axvline(
    3.097,
    color="red",
    linestyle="--",
    label="J/psi (3.097 GeV)"
)

axes[1].axvline(
    9.460,
    color="darkgreen",
    linestyle="--",
    label="Upsilon (9.460 GeV)"
)

axes[1].set_title("Low-Mass Resonance Region")
axes[1].set_xlabel("Invariant Mass (GeV)")
axes[1].set_ylabel("Events / 0.05 GeV")
axes[1].legend()
axes[1].grid(alpha=0.2)


# 3. Z boson region

axes[2].hist(
    mass,
    bins=np.arange(70, 110.5, 0.5),
    color="royalblue",
    alpha=0.8
)

axes[2].axvline(
    91.188,
    color="red",
    linestyle="--",
    label="Z boson (91.188 GeV)"
)

axes[2].set_title("Z Boson Resonance Region")
axes[2].set_xlabel("Invariant Mass (GeV)")
axes[2].set_ylabel("Events / 0.5 GeV")
axes[2].legend()
axes[2].grid(alpha=0.2)


# Save visualization

fig.suptitle(
    "CMS Open Data — 100,000 Dimuon Events",
    fontsize=17,
    fontweight="bold"
)


output_path = OUTPUT_DIR / "mass_spectrum.png"

fig.savefig(output_path, dpi=300)

print(f"Figure saved to: {output_path}")

plt.show()