from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parent

DATA_PATH = (
    PROJECT_ROOT / "data" / "processed" / "dimuon_enriched.csv"
)


st.set_page_config(
    page_title="Particle Collision Analysis",
    layout="wide"
)


@st.cache_data
def load_data(path, modified_time):

    return pd.read_csv(path)


st.title("Particle Collision Analysis")

st.caption(
    "Scientific computing and interactive analysis "
    "of CMS Open Data — 2011"
)


if not DATA_PATH.exists():

    st.error("Processed dataset not found.")

    st.code(
        r".\.venv\Scripts\python.exe scripts/verify_physics.py"
    )

    st.stop()


df = load_data(
    DATA_PATH,
    DATA_PATH.stat().st_mtime_ns
)


# Dataset overview

total_events = len(df)

flagged_events = int(df["has_discrepancy"].sum())

unflagged_events = total_events - flagged_events


col1, col2, col3, col4 = st.columns(4)

col1.metric("Total events", f"{total_events:,}")

col2.metric("Flagged events", f"{flagged_events:,}")

col3.metric("Unflagged events", f"{unflagged_events:,}")

col4.metric(
    "Flagged percentage",
    f"{flagged_events / total_events * 100:.2f}%"
)

# Dashboard sections

spectrum_tab, quality_tab, resonance_tab, performance_tab = st.tabs(
    [
        "Mass Spectrum",
        "Data Quality",
        "Resonance Analysis",
        "Performance"
    ]
)

REPORTS = PROJECT_ROOT / "reports"


# Sidebar controls

st.sidebar.header("Spectrum controls")

dataset_selection = st.sidebar.selectbox(
    "Dataset",
    ["All events", "Unflagged events", "Flagged events"]
)

mass_selection = st.sidebar.selectbox(
    "Mass calculation",
    ["Recorded mass", "Reconstructed mass"]
)

mass_range = st.sidebar.slider(
    "Mass range (GeV)",
    0.0, 300.0,
    (0.0, 120.0),
    step=0.5
)

number_of_bins = st.sidebar.slider(
    "Histogram bins",
    20, 1000, 240,
    step=20
)

log_scale = st.sidebar.checkbox(
    "Logarithmic scale",
    value=False
)


# TAB 1: MASS SPECTRUM

with spectrum_tab:

    filtered = df

    if dataset_selection == "Unflagged events":

        filtered = filtered.loc[
            ~filtered["has_discrepancy"]
        ]

    elif dataset_selection == "Flagged events":

        filtered = filtered.loc[
            filtered["has_discrepancy"]
        ]

    mass_column = (
        "M"
        if mass_selection == "Recorded mass"
        else "calculated_M"
    )

    lower, upper = mass_range

    filtered = filtered.loc[
        filtered[mass_column].between(lower, upper)
    ]

    st.subheader("Dimuon invariant mass spectrum")

    st.caption(f"{len(filtered):,} selected events")

    if lower >= upper or filtered.empty:

        st.warning("Select a non-empty mass range.")

    else:

        fig, ax = plt.subplots(figsize=(12, 5))

        bins = np.linspace(
            lower,
            upper,
            number_of_bins + 1
        )

        ax.hist(
            filtered[mass_column],
            bins=bins,
            color="#157f83",
            alpha=0.85
        )

        references = [
            ("J/psi", 3.097, "#dc2626"),
            ("Upsilon", 9.460, "#16a34a"),
            ("Z boson", 91.188, "#9333ea")
        ]

        for particle, mass, color in references:

            if lower <= mass <= upper:

                ax.axvline(
                    mass,
                    color=color,
                    linestyle="--",
                    linewidth=1.5,
                    label=f"{particle} ({mass} GeV)"
                )

        if log_scale:

            ax.set_yscale("log")

        ax.set_xlabel("Invariant mass (GeV)")
        ax.set_ylabel("Events per bin")
        ax.set_xlim(lower, upper)
        ax.grid(alpha=0.2)

        if ax.get_legend_handles_labels()[0]:

            ax.legend()

        fig.tight_layout()

        st.pyplot(fig)

        plt.close(fig)

    st.subheader("Event explorer")

    st.dataframe(
        filtered.head(200),
        hide_index=True
    )

    st.caption("Showing up to 200 selected events.")


# TAB 2: DATA QUALITY

with quality_tab:

    st.subheader("Numerical verification")

    st.caption(
        "Statistics for the complete dataset "
        "using the provisional 0.01 GeV thresholds."
    )

    quality_counts = pd.DataFrame({
        "Check": [
            "Muon 1 momentum",
            "Muon 2 momentum",
            "Invariant mass",
            "Negative mass squared"
        ],
        "Flagged": [
            int(df["pt1_discrepancy"].sum()),
            int(df["pt2_discrepancy"].sum()),
            int(df["mass_discrepancy"].sum()),
            int(df["negative_mass_squared"].sum())
        ]
    })

    st.bar_chart(
        quality_counts.set_index("Check")
    )

    st.caption(
        "An event can trigger more than one check, "
        "so these counts should not be added together."
    )

    st.subheader("Reconstruction error statistics")

    st.dataframe(
        df[
            ["pt1_error", "pt2_error", "mass_error"]
        ].describe(
            percentiles=[0.5, 0.95, 0.99]
        )
    )

    st.subheader("Investigate largest discrepancies")

    error_column = st.selectbox(
        "Error measurement",
        ["pt1_error", "pt2_error", "mass_error"]
    )

    st.dataframe(
        df.nlargest(20, error_column)[
            [
                "Run",
                "Event",
                "type1",
                "type2",
                "pt1_error",
                "pt2_error",
                "mass_error",
                "has_discrepancy"
            ]
        ],
        hide_index=True
    )


# TAB 3: RESONANCE ANALYSIS

with resonance_tab:

    st.subheader("Particle resonance estimates")

    st.caption(
        "Baseline estimates from predefined search "
        "windows using recorded invariant masses."
    )

    resonance_path = REPORTS / "resonance_results.csv"

    if resonance_path.exists():

        resonance_results = pd.read_csv(resonance_path)

        st.dataframe(
            resonance_results.round(4),
            hide_index=True
        )

    else:

        st.info("Run scripts/detect_resonances.py first.")

    st.subheader("Robustness analysis")

    comparison_path = REPORTS / "resonance_comparison.csv"

    if comparison_path.exists():

        comparison = pd.read_csv(comparison_path)

        comparison_table = comparison.pivot(
            index="particle",
            columns="dataset",
            values="estimated_mass"
        )

        st.dataframe(comparison_table.round(4))

        stable = (
            comparison.groupby("particle")["estimated_mass"]
            .nunique()
            .eq(1)
            .all()
        )

        if stable:

            st.success(
                "Estimated peak-bin positions were identical "
                "across the four analysis conditions."
            )

        else:

            st.info("Peak positions vary across conditions.")

    figure_path = REPORTS / "figures" / "mass_spectrum.png"

    if figure_path.exists():

        st.image(str(figure_path))

    st.caption(
        "These are histogram-based estimates, not "
        "precision measurements of particle masses."
    )


# TAB 4: PERFORMANCE

with performance_tab:

    st.subheader("Vectorization benchmark")

    performance_path = REPORTS / "performance_benchmark.csv"

    if performance_path.exists():

        performance = pd.read_csv(performance_path)

        st.dataframe(
            performance.round(3),
            hide_index=True
        )

    performance_figure = (
        REPORTS / "figures" / "performance_comparison.png"
    )

    if performance_figure.exists():

        st.image(str(performance_figure))

    st.caption(
        "Measured on Windows, using five repeated runs "
        "per method. File I/O excluded."
    )

    st.subheader("Chunk processing benchmark")

    chunk_path = REPORTS / "chunk_benchmark.csv"

    if chunk_path.exists():

        chunk_results = pd.read_csv(chunk_path)

        st.dataframe(
            chunk_results.round(3),
            hide_index=True
        )

    chunk_figure = (
        REPORTS / "figures" / "chunk_tradeoff.png"
    )

    if chunk_figure.exists():

        st.image(str(chunk_figure))

    st.caption(
        "Single-run execution times and estimated "
        "DataFrame footprints, not peak process RAM."
    )


st.divider()

st.caption(
    "Developed by Sami Thaalba | "
    "Educational analysis using CMS Open Data — Record 5201"
)