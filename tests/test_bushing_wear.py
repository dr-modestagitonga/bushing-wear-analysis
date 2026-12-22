import numpy as np
import pytest

from bushing_wear import (
    clearance_growth,
    compare_finishes,
    relative_uncertainty,
    simulate,
    specific_wear_rate,
    specimens_needed,
)


def rates(rate, seed, specimens=6):
    x, y = simulate(rate, specimens, seed=seed)
    return [clearance_growth(x, row, running_in_km=4).rate for row in y]


def test_specific_wear_rate_by_hand():
    # 8.8 mg of bronze at 8.8 g/cm^3 is 1 mm^3; over 100 N and 1000 m that is 1e-5.
    assert specific_wear_rate(8.8, 8.8, 100, 1000) == pytest.approx(1e-5)


def test_exact_line_is_recovered():
    x = np.arange(6.0)
    fit = clearance_growth(x, 40 + 1.7 * x)
    assert fit.rate == pytest.approx(1.7)
    assert fit.standard_error == pytest.approx(0, abs=1e-9)


def test_running_in_would_bias_the_rate():
    x, y = simulate(1.0, specimens=200, seed=1)
    with_it = np.mean([clearance_growth(x, r).rate for r in y])
    without = np.mean([clearance_growth(x, r, 4).rate for r in y])
    assert without == pytest.approx(1.0, abs=0.04)
    assert with_it > without + 0.04


def test_interval_covers_the_true_difference_about_95_percent_of_the_time():
    hits = 0
    for seed in range(400):
        c = compare_finishes(rates(1.2, 2 * seed), rates(0.9, 2 * seed + 1))
        hits += c.low <= 0.3 <= c.high
    assert 0.92 <= hits / 400 <= 0.98


def test_verdicts():
    clear = compare_finishes([2.0, 2.1, 1.9, 2.05], [1.0, 1.1, 0.9, 1.05])
    assert clear.verdict(0.3) == "justified"
    assert clear.verdict(3.0) == "not justified"
    assert clear.verdict(1.0).startswith("undecided")


def test_uncertainty_combines_in_quadrature():
    assert relative_uncertainty(0.03, 0.04) == pytest.approx(0.05)


def test_specimen_count_matches_a_standard_table():
    # One standard deviation, 80% power, two-sided 5%: 17 per group.
    assert specimens_needed(1.0, 1.0) == 17


def test_bad_input_is_refused():
    with pytest.raises(ValueError):
        specific_wear_rate(1, 8.8, 0, 100)
    with pytest.raises(ValueError):
        clearance_growth([0, 1, 2], [1, 2, 3], running_in_km=2)
    with pytest.raises(ValueError):
        compare_finishes([1.0], [1.0, 2.0])
