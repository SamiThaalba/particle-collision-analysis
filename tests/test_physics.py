import numpy as np
import pandas as pd
import pytest

from particle_analysis.physics import (
    transverse_momentum,
    invariant_mass_squared,
    enrich_events
)


@pytest.fixture
def valid_event():

    return pd.DataFrame({
        "E1": [5.0],
        "px1": [3.0],
        "py1": [4.0],
        "pz1": [0.0],
        "pt1": [5.0],

        "E2": [5.0],
        "px2": [-3.0],
        "py2": [-4.0],
        "pz2": [0.0],
        "pt2": [5.0],

        "M": [10.0]
    })


def test_transverse_momentum():

    result = transverse_momentum(3, 4)

    assert result == pytest.approx(5.0)


def test_zero_transverse_momentum():

    assert transverse_momentum(0, 0) == 0


def test_vectorized_transverse_momentum():

    px = np.array([3, 5, 0])
    py = np.array([4, 12, 0])

    result = transverse_momentum(px, py)

    np.testing.assert_allclose(
        result,
        [5, 13, 0]
    )


def test_invariant_mass_squared():

    result = invariant_mass_squared(
        10, 0, 0, 0
    )

    assert result == pytest.approx(100.0)


def test_valid_event(valid_event):

    result = enrich_events(valid_event)

    assert result["calculated_M"].iloc[0] == pytest.approx(10.0)

    assert not result["has_discrepancy"].iloc[0]


def test_negative_mass_squared(valid_event):

    valid_event.loc[0, "E1"] = 1.0
    valid_event.loc[0, "E2"] = 1.0
    valid_event.loc[0, "px2"] = 3.0

    result = enrich_events(valid_event)

    assert result["negative_mass_squared"].iloc[0]

    assert np.isnan(result["calculated_M"].iloc[0])

    assert result["has_discrepancy"].iloc[0]


def test_momentum_discrepancy(valid_event):

    valid_event.loc[0, "pt1"] = 7.0

    result = enrich_events(valid_event)

    assert result["pt1_discrepancy"].iloc[0]

    assert result["has_discrepancy"].iloc[0]


def test_mass_discrepancy(valid_event):

    valid_event.loc[0, "M"] = 12.0

    result = enrich_events(valid_event)

    assert result["mass_discrepancy"].iloc[0]


def test_inside_tolerance(valid_event):

    valid_event.loc[0, "pt1"] = 5.001

    result = enrich_events(valid_event)

    assert not result["pt1_discrepancy"].iloc[0]


def test_original_data_preserved(valid_event):

    original = valid_event.copy(deep=True)

    enrich_events(valid_event)

    pd.testing.assert_frame_equal(
        valid_event,
        original
    )


def test_invalid_tolerance(valid_event):

    with pytest.raises(ValueError):

        enrich_events(
            valid_event,
            pt_tolerance=-1
        )