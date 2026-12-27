# Particle Collision Analysis

An educational scientific computing project analyzing 100,000 real dimuon collision events from the CMS experiment at the Large Hadron Collider.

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

## Preliminary results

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
| Flagged events | 5,858 |
| Unflagged events | 94,142 |

Flags use provisional numerical discrepancy thresholds of 0.01 GeV and include undefined reconstructed masses. They do not imply that the events are physically invalid. The original data are preserved.

## Technologies

Python, NumPy, Pandas, Matplotlib, Git and GitHub.

## Development status

Initial data analysis has been performed locally. Source scripts, figures and result tables will be synchronized to this repository as development progresses. Upcoming work includes modular architecture, performance benchmarks, automated testing, continuous integration and an interactive dashboard.

## Author

Sami Thaalba
