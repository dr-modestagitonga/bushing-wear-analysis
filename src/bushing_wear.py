"""Wear rate and clearance growth from replicated bushing tests.

The questions are how fast clearance grows, how sure that figure is, and whether one bore
finish beats another by enough to repay its machining cost.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import stats


@dataclass(frozen=True)
class WearRate:
    """Steady wear rate with its standard error."""

    rate: float
    standard_error: float
    points: int


def specific_wear_rate(
    mass_loss_mg: float, density_g_cm3: float, load_n: float, distance_m: float
) -> float:
    """Specific wear rate in mm^3 / (N m)."""
    if min(density_g_cm3, load_n, distance_m) <= 0 or mass_loss_mg < 0:
        raise ValueError("density, load and distance must be positive and mass loss not negative")
    return mass_loss_mg / density_g_cm3 / (load_n * distance_m)  # mg / (g/cm^3) = mm^3


def relative_uncertainty(*relative: float) -> float:
    """Combined relative standard uncertainty of a product or quotient."""
    return float(np.sqrt(np.sum(np.square(relative))))


def clearance_growth(distance_km, clearance_um, running_in_km: float = 0.0) -> WearRate:
    """Clearance growth (um per km) after running-in, by least squares."""
    x, y = np.asarray(distance_km, dtype=float), np.asarray(clearance_um, dtype=float)
    if x.shape != y.shape:
        raise ValueError("distance and clearance must be the same length")
    keep = x >= running_in_km
    if keep.sum() < 3:
        raise ValueError("at least three readings are needed after running-in")
    fit = stats.linregress(x[keep], y[keep])
    return WearRate(float(fit.slope), float(fit.stderr), int(keep.sum()))


@dataclass(frozen=True)
class Comparison:
    """Difference in mean wear rate (first minus second) with a confidence interval."""

    difference: float
    low: float
    high: float
    p_value: float

    def verdict(self, worthwhile: float) -> str:
        """Compare the interval with the smallest saving that repays the extra machining."""
        if worthwhile <= 0:
            raise ValueError("worthwhile must be positive")
        if self.low >= worthwhile:
            return "justified"
        if self.high < worthwhile:
            return "not justified"
        return "undecided: test more specimens"


def compare_finishes(rough_rates, fine_rates, confidence: float = 0.95) -> Comparison:
    """Compare two finishes using one wear rate per specimen (Welch's method).

    Repeated readings on one specimen are not replicates, so reduce each specimen to a
    single rate first.
    """
    a, b = np.asarray(rough_rates, dtype=float), np.asarray(fine_rates, dtype=float)
    if min(a.size, b.size) < 2:
        raise ValueError("each finish needs at least two specimens")
    result = stats.ttest_ind(a, b, equal_var=False)
    interval = result.confidence_interval(confidence)
    difference = float(a.mean() - b.mean())
    return Comparison(difference, float(interval.low), float(interval.high), float(result.pvalue))


def specimens_needed(spread: float, difference: float, confidence=0.95, power=0.8) -> int:
    """Specimens per finish needed to detect ``difference`` given specimen ``spread``."""
    if spread <= 0 or difference <= 0:
        raise ValueError("spread and difference must be positive")
    for n in range(2, 10_000):
        df, shift = 2 * n - 2, difference / (spread * np.sqrt(2 / n))
        critical = stats.t.ppf((1 + confidence) / 2, df)
        reached = stats.nct.sf(critical, df, shift) + stats.nct.cdf(-critical, df, shift)
        if reached >= power:
            return n
    raise ValueError("the difference is too small to detect with a practical number of tests")


def simulate(
    rate: float,
    specimens: int = 6,
    spread: float = 0.15,
    reading_error: float = 0.4,
    running_in: float = 3.0,
    seed: int = 0,
) -> tuple[np.ndarray, np.ndarray]:
    """Simulate distance (km) and clearance (um), one row of clearance per specimen."""
    rng = np.random.default_rng(seed)
    distance = np.arange(0, 21, 2.0)
    rates = rng.normal(rate, spread, (specimens, 1))
    start = rng.normal(40, 1.5, (specimens, 1))
    wear = start + rates * distance + running_in * (1 - np.exp(-distance / 1.0))
    return distance, wear + rng.normal(0, reading_error, wear.shape)
