# Particle Collision Analysis

[![Continuous Integration](https://github.com/SamiThaalba/particle-collision-analysis/actions/workflows/ci.yml/badge.svg)](https://github.com/SamiThaalba/particle-collision-analysis/actions/workflows/ci.yml)

An educational scientific computing project analyzing 100,000 real dimuon collision events from the CMS experiment at the Large Hadron Collider.

## Interactive dashboard

![Particle Collision Analysis dashboard showing the reconstructed dimuon mass spectrum on a logarithmic scale](reports/figures/dashboard.webp)

The local Streamlit application provides four views:

- **Mass Spectrum:** recorded or reconstructed invariant mass, all/flagged/unflagged events, adjustable mass range and bin count, logarithmic scale and an event explorer.
- **Data Quality:** numerical discrepancy counts, reconstruction error statistics and inspection of the largest discrepancies.
- **Resonance Analysis:** histogram peak estimates and a comparison across the four analysis conditions.
- **Performance:** measured scalar-versus-vectorized timings and chunk-processing memory–runtime trade-offs.

The screenshot is from an actual local run. The dashboard is not hosted publicly; follow the instructions below to reproduce it.

## Objectives

- Validate scientific datasets and identify numerical discrepancies.
- Independently reconstruct transverse momentum and invariant mass.
- Engineer data-quality features and visualize resonance spectra.
- Estimate peak positions and evaluate the robustness of those estimates.
- Develop reproducible, efficient scientific data-processing software.

## Dataset

- Source: [CERN Open Data Portal — record 5201](https://opendata.cern.ch/record/5201)
- Experiment: CMS; data recorded in 2011
- Events: 100,000; original columns: 21
- Dataset license: CC0
- [Download the CSV](https://opendata.cern.ch/record/5201/files/Dimuon_DoubleMu.csv)

This reduced dataset is intended for education and outreach, not full physics analysis.

## Analysis results

The following results were obtained by running the analysis locally.

| Particle | Reference mass (GeV) | Histogram peak estimate (GeV) |
| --- | ---: | ---: |
| J/ψ | 3.097 | 3.075 |
| Upsilon | 9.460 | 9.475 |
| Z boson | 91.188 | 91.250 |

Peak-bin centers were identical across recorded, reconstructed, unflagged, and unflagged reconstructed samples at the chosen bin widths. The estimates are exploratory and are not precision mass measurements.

### Data quality

| Metric | Result |
| --- | ---: |
| Missing values | 0 |
| Identical duplicate records | 0 |
| Repeated Run/Event identifiers | 0 |
| Infinite values | 0 |
| Negative reconstructed mass squared | 1 |
| Flagged events | 5,858 |
| Unflagged events | 94,142 |

Flags use provisional numerical discrepancy thresholds of 0.01 GeV and include undefined reconstructed masses. They do not imply that the events are physically invalid. The original data are preserved. The cause of discrepancies has not been independently established.

## Mass spectrum

![Dimuon invariant mass spectrum](reports/figures/mass_spectrum.png)

[Peak estimates](reports/resonance_results.csv) · [Robustness comparison](reports/resonance_comparison.csv)

## Performance benchmarks

Measured locally on Windows with Python 3.14.3. Both numerical methods passed equivalence checks before timing; reported times are medians of five repetitions and exclude file I/O.

| Events | Python loop (ms) | NumPy (ms) | Speedup |
| ---: | ---: | ---: | ---: |
| 1,000 | 1.258 | 0.030 | 41.37× |
| 10,000 | 12.840 | 0.183 | 70.09× |
| 100,000 | 141.582 | 3.501 | 40.44× |

![Measured vectorization runtime and speedup](reports/figures/performance_comparison.png)

[Raw timing results](reports/performance_benchmark.csv)

### Chunk-based processing

| Batch size | Execution time (ms) | Estimated DataFrame footprint (MiB) | Reduction |
| --- | ---: | ---: | ---: |
| Full dataset | 59.254 | 53.883 | 0% |
| 1,000 | 390.466 | 0.539 | 99% |
| 5,000 | 302.736 | 2.694 | 95% |
| 10,000 | 197.213 | 5.389 | 90% |
| 25,000 | 158.430 | 13.471 | 75% |

All batch sizes produced matching event counts, discrepancy counts, negative-mass-squared counts and invariant-mass histograms. Chunk timings are single-run, end-to-end measurements including file I/O and memory accounting. Memory estimates cover the input and enriched DataFrames, not peak process RAM or temporary arrays. These results demonstrate a memory–runtime trade-off rather than a universal performance guarantee.

![Chunk processing memory versus runtime](reports/figures/chunk_tradeoff.png)

[Raw chunk benchmark results](reports/chunk_benchmark.csv)

## Project architecture

```text
CMS Open Data CSV (local)
    -> structural validation
    -> reusable NumPy physics calculations and quality flags
    -> enriched CSV (local)
    -> resonance analysis, comparisons and benchmarks
    -> compact reports, figures and Streamlit dashboard
```

- `src/particle_analysis/`: reusable scientific calculations.
- `scripts/`: reproducible analysis and benchmarking entry points.
- `tests/`: unit and integration tests.
- `reports/`: small result tables and figures.
- `app.py`: interactive analysis interface.
- `.github/workflows/ci.yml`: cross-platform test automation.

## Automated testing

The local Windows test run passed all 16 tests (11 unit and 5 integration tests). Tests cover physical calculations, discrepancy flags, tolerance handling, preservation of source data, chunk aggregation and numerical equivalence. A cross-platform GitHub Actions workflow runs on Windows and Ubuntu. The dashboard commit passed CI; dashboard interactions were checked manually. Automated tests cover the scientific calculation and processing pipeline, not the user interface.

[Continuous integration](https://github.com/SamiThaalba/particle-collision-analysis/actions)

## Run locally

From the repository root, create a virtual environment and install the dependencies and local package:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -e . --no-deps
```

Download the source CSV to `data/raw/dimuon.csv`:

```powershell
New-Item -ItemType Directory -Force data/raw
curl.exe -fL --retry 3 "https://opendata.cern.ch/record/5201/files/Dimuon_DoubleMu.csv" -o "data/raw/dimuon.csv"
```

Check the download before processing (100,000 events and 21 columns are expected). The locally verified file size was 13,935,840 bytes. The SHA-256 fingerprint recorded for that local copy was `58CAA45C580F8BCF4B457281C8525A56DE0E0B8EB0E0B29E86A9B655A8E64D35`; this is a local reproducibility record, not an independently verified publisher checksum.

Run the analysis in order:

```powershell
.\.venv\Scripts\python.exe scripts/inspect_data.py
.\.venv\Scripts\python.exe scripts/validate_data.py
.\.venv\Scripts\python.exe scripts/verify_physics.py
.\.venv\Scripts\python.exe scripts/plot_mass_spectrum.py
.\.venv\Scripts\python.exe scripts/detect_resonances.py
.\.venv\Scripts\python.exe scripts/compare_resonances.py
.\.venv\Scripts\python.exe scripts/benchmark_physics.py
.\.venv\Scripts\python.exe scripts/benchmark_chunks.py
.\.venv\Scripts\python.exe scripts/plot_benchmarks.py
.\.venv\Scripts\python.exe -m pytest tests/ -v
```

### Launch the dashboard

After generating the enriched dataset and reports, install the optional dashboard dependency and launch Streamlit:

```powershell
.\.venv\Scripts\python.exe -m pip install -c requirements.txt -r requirements-dashboard.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open http://localhost:8501 in your browser.

The reusable calculations live in `src/particle_analysis/physics.py`. Raw and processed CSV data remain local; compact result tables, figures and a dashboard screenshot are included in the repository.

## Technologies

Python, NumPy, Pandas, Matplotlib, Streamlit, pytest, Git and GitHub Actions.

## Development status

The core scientific pipeline, reusable calculations, resonance robustness, numerical performance benchmarks, chunk processing, automated tests and interactive dashboard are implemented.

## Limitations and future work

- The reduced dataset is educational; histogram peak-bin centers depend on binning and are not precision measurements with fitted uncertainties.
- Discrepancy flags are provisional numerical checks, not ground-truth anomaly labels or evidence of new physics.
- Benchmark results reflect one machine and workload; chunk footprint estimates are not direct peak RAM measurements.
- Public deployment, automated UI tests and statistical resonance fitting are possible future extensions.

## Author

Sami Thaalba
