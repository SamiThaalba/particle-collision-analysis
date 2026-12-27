"""Vectorized physical calculations and data-quality features."""
import numpy as np
import pandas as pd

PT_TOLERANCE = 0.01
MASS_TOLERANCE = 0.01


def transverse_momentum(px, py):
    """Return transverse momentum from Cartesian components."""
    return np.hypot(px, py)


def invariant_mass_squared(energy, px, py, pz):
    """Return squared invariant mass in natural units (c = 1)."""
    return energy**2 - px**2 - py**2 - pz**2


def enrich_events(
    events: pd.DataFrame,
    pt_tolerance: float = PT_TOLERANCE,
    mass_tolerance: float = MASS_TOLERANCE,
) -> pd.DataFrame:
    """Return a copy with reconstructed quantities and discrepancy flags.

    Input is expected to have passed structural and numerical validation.
    Negative mass squared is flagged; its square root remains undefined.
    The thresholds are exploratory, not official CMS selection criteria.
    """
    if not np.isfinite(pt_tolerance) or pt_tolerance < 0:
        raise ValueError("pt_tolerance must be finite and non-negative")
    if not np.isfinite(mass_tolerance) or mass_tolerance < 0:
        raise ValueError("mass_tolerance must be finite and non-negative")

    df = events.copy()
    df["calculated_pt1"] = transverse_momentum(df["px1"], df["py1"])
    df["calculated_pt2"] = transverse_momentum(df["px2"], df["py2"])

    mass_squared = invariant_mass_squared(
        df["E1"] + df["E2"],
        df["px1"] + df["px2"],
        df["py1"] + df["py2"],
        df["pz1"] + df["pz2"],
    )
    negative_mass_squared = mass_squared < 0
    df["calculated_M"] = np.sqrt(mass_squared.where(mass_squared >= 0))

    df["pt1_error"] = (df["calculated_pt1"] - df["pt1"]).abs()
    df["pt2_error"] = (df["calculated_pt2"] - df["pt2"]).abs()
    df["mass_error"] = (df["calculated_M"] - df["M"]).abs()
    df["mass_squared"] = mass_squared

    df["pt1_discrepancy"] = df["pt1_error"] > pt_tolerance
    df["pt2_discrepancy"] = df["pt2_error"] > pt_tolerance
    df["mass_discrepancy"] = (
        (df["mass_error"] > mass_tolerance) | negative_mass_squared
    )
    df["negative_mass_squared"] = negative_mass_squared
    df["has_discrepancy"] = (
        df["pt1_discrepancy"] | df["pt2_discrepancy"] | df["mass_discrepancy"]
    )
    return df
