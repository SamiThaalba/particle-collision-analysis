"""Compare scalar Python and NumPy for the same collision calculations."""
from pathlib import Path
from statistics import median
from time import perf_counter
import math

import numpy as np
import pandas as pd

from particle_analysis.physics import (
    invariant_mass_squared,
    transverse_momentum,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "raw" / "dimuon.csv"
OUTPUT_PATH = PROJECT_ROOT / "reports" / "performance_benchmark.csv"

COLUMNS = ["E1", "px1", "py1", "pz1", "E2", "px2", "py2", "pz2"]
SAMPLE_SIZES = (1_000, 10_000, 100_000)
REPEATS = 5


def scalar_calculations(values: np.ndarray) -> np.ndarray:
    """Compute pt1, pt2 and invariant mass one event at a time."""
    result = np.empty((len(values), 3), dtype=np.float64)

    for i, row in enumerate(values):
        e1, x1, y1, z1, e2, x2, y2, z2 = map(float, row)

        total_energy = e1 + e2
        px, py, pz = x1 + x2, y1 + y2, z1 + z2
        mass_squared = total_energy**2 - px**2 - py**2 - pz**2

        result[i] = (
            math.hypot(x1, y1),
            math.hypot(x2, y2),
            math.sqrt(mass_squared) if mass_squared >= 0 else math.nan,
        )

    return result


def vectorized_calculations(values: np.ndarray) -> np.ndarray:
    """Compute the same three quantities with array operations."""
    e1, x1, y1, z1, e2, x2, y2, z2 = values.T

    mass_squared = invariant_mass_squared(
        e1 + e2, x1 + x2, y1 + y2, z1 + z2
    )
    masses = np.sqrt(np.where(mass_squared >= 0, mass_squared, np.nan))

    return np.column_stack((
        transverse_momentum(x1, y1),
        transverse_momentum(x2, y2),
        masses,
    ))


def benchmark(values: np.ndarray, repeats: int = REPEATS) -> dict:
    """Warm up both functions, validate outputs and time repeated runs."""
    expected = scalar_calculations(values)
    actual = vectorized_calculations(values)
    np.testing.assert_allclose(
        actual, expected, rtol=1e-8, atol=1e-6, equal_nan=True
    )

    scalar_times = []
    vector_times = []

    # Alternate execution order to reduce systematic order effects.
    for i in range(repeats):
        methods = [
            (scalar_calculations, scalar_times),
            (vectorized_calculations, vector_times),
        ]
        if i % 2:
            methods.reverse()

        for function, times in methods:
            start = perf_counter()
            function(values)
            times.append(perf_counter() - start)

    scalar_seconds = median(scalar_times)
    vector_seconds = median(vector_times)

    return {
        "events": len(values),
        "repeats": repeats,
        "scalar_ms": scalar_seconds * 1000,
        "vectorized_ms": vector_seconds * 1000,
        "speedup": scalar_seconds / vector_seconds,
        "scalar_events_per_second": len(values) / scalar_seconds,
        "vectorized_events_per_second": len(values) / vector_seconds,
    }


def main():
    df = pd.read_csv(DATA_PATH)
    # Both methods receive identical in-memory input. File I/O and conversion
    # are excluded from timed sections.
    values = df[COLUMNS].to_numpy(dtype=np.float64)

    if len(values) < max(SAMPLE_SIZES):
        raise ValueError("The complete 100,000-event dataset is required.")

    results = []
    for size in SAMPLE_SIZES:
        results.append(benchmark(values[:size]))

    report = pd.DataFrame(results)
    print("=== PHYSICS PERFORMANCE BENCHMARK ===")
    print("Both methods passed numerical equivalence checks.")
    print("Median of five runs; file I/O excluded. Times in milliseconds.")
    print(report.round(3).to_string(index=False))

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    report.to_csv(OUTPUT_PATH, index=False)
    print(f"\nSaved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
