import numpy as np
import pandas as pd
import pytest

from scripts import benchmark_chunks
from scripts import benchmark_physics


@pytest.fixture
def sample_events():

    return pd.DataFrame({
        "E1": [5.0, 5.0, 1.0],
        "px1": [3.0, 3.0, 3.0],
        "py1": [4.0, 4.0, 0.0],
        "pz1": [0.0, 0.0, 0.0],
        "pt1": [5.0, 7.0, 3.0],

        "E2": [5.0, 5.0, 1.0],
        "px2": [-3.0, -3.0, 3.0],
        "py2": [-4.0, -4.0, 0.0],
        "pz2": [0.0, 0.0, 0.0],
        "pt2": [5.0, 5.0, 3.0],

        "M": [10.0, 10.0, 1.0]
    })


def test_full_pipeline(
    sample_events,
    tmp_path,
    monkeypatch
):

    csv_path = tmp_path / "sample.csv"

    sample_events.to_csv(csv_path, index=False)

    monkeypatch.setattr(
        benchmark_chunks,
        "DATA_PATH",
        csv_path
    )

    result = benchmark_chunks.run_experiment()

    assert result["events"] == 3

    assert result["flagged"] == 2

    assert result["negative_mass"] == 1

    assert result["histogram"].sum() == 3


@pytest.mark.parametrize("chunk_size", [1, 2, 10])
def test_chunk_consistency(
    sample_events,
    tmp_path,
    monkeypatch,
    chunk_size
):

    csv_path = tmp_path / "sample.csv"

    sample_events.to_csv(csv_path, index=False)

    monkeypatch.setattr(
        benchmark_chunks,
        "DATA_PATH",
        csv_path
    )

    full = benchmark_chunks.run_experiment()

    chunked = benchmark_chunks.run_experiment(chunk_size)

    assert full["events"] == chunked["events"]

    assert full["flagged"] == chunked["flagged"]

    assert full["negative_mass"] == chunked["negative_mass"]

    np.testing.assert_array_equal(
        full["histogram"],
        chunked["histogram"]
    )


def test_scalar_vectorized_consistency(sample_events):

    values = sample_events[
        benchmark_physics.COLUMNS
    ].to_numpy(dtype=np.float64)

    scalar_result = (
        benchmark_physics.scalar_calculations(values)
    )

    vectorized_result = (
        benchmark_physics.vectorized_calculations(values)
    )

    np.testing.assert_allclose(
        scalar_result,
        vectorized_result,
        rtol=1e-8,
        atol=1e-6,
        equal_nan=True
    )