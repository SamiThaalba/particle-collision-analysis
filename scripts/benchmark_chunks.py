from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

from particle_analysis.physics import enrich_events

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = PROJECT_ROOT / "data" / "raw" / "dimuon.csv"

BINS = np.arange(0, 300.5, 0.5)


def process_batches(batches):

    total_events = 0
    flagged_events = 0
    negative_mass_events = 0

    peak_memory_bytes = 0

    histogram = np.zeros(len(BINS) - 1, dtype=np.int64)

    for chunk in batches:

        processed = enrich_events(chunk)

        total_events += len(processed)

        flagged_events += processed["has_discrepancy"].sum()

        negative_mass_events += (
            processed["negative_mass_squared"].sum()
        )

        counts, _ = np.histogram(processed["M"], bins=BINS)

        histogram += counts

        estimated_bytes = (
            chunk.memory_usage(deep=True).sum()
            + processed.memory_usage(deep=True).sum()
        )

        peak_memory_bytes = max(
            peak_memory_bytes,
            estimated_bytes
        )

    return {
        "events": total_events,
        "flagged": flagged_events,
        "negative_mass": negative_mass_events,
        "memory_mib": peak_memory_bytes / (1024 ** 2),
        "histogram": histogram
    }


def run_experiment(chunk_size=None):

    start = perf_counter()

    if chunk_size is None:

        result = process_batches(
            [pd.read_csv(DATA_PATH)]
        )

    else:

        with pd.read_csv(
            DATA_PATH,
            chunksize=chunk_size
        ) as reader:

            result = process_batches(reader)

    result["execution_ms"] = (
        perf_counter() - start
    ) * 1000

    return result


def main():

    baseline = run_experiment()

    results = []

    for chunk_size in [None, 1000, 5000, 10000, 25000]:

        result = (
            baseline
            if chunk_size is None
            else run_experiment(chunk_size)
        )

        assert result["events"] == baseline["events"]

        assert result["flagged"] == baseline["flagged"]

        assert (
            result["negative_mass"]
            == baseline["negative_mass"]
        )

        np.testing.assert_array_equal(
            result["histogram"],
            baseline["histogram"]
        )

        memory_reduction = (
            1 - result["memory_mib"] / baseline["memory_mib"]
        ) * 100

        results.append({
            "method": (
                "Full dataset"
                if chunk_size is None
                else f"Chunks of {chunk_size}"
            ),
            "events": result["events"],
            "flagged": result["flagged"],
            "execution_ms": result["execution_ms"],
            "estimated_memory_mib": result["memory_mib"],
            "memory_reduction_percent": memory_reduction
        })

    report = pd.DataFrame(results)

    print("=== CHUNK PROCESSING BENCHMARK ===")

    print(report.round(3).to_string(index=False))

    print("\nAll methods produced identical summary results.")

    output_path = (
        PROJECT_ROOT / "reports" / "chunk_benchmark.csv"
    )

    report.to_csv(output_path, index=False)

    print(f"\nSaved to: {output_path}")


if __name__ == "__main__":
    main()