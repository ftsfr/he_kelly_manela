"""The two regressions behind Tables 4 and 5, on made-up returns with a known answer."""

import numpy as np
import pandas as pd
import pytest

import compare_to_papers as c

RANDOM = np.random.default_rng(0)
QUARTERS = pd.period_range("1980Q1", periods=60, freq="Q")


@pytest.fixture
def factors():
    return pd.DataFrame(RANDOM.normal(0, 5, (60, 2)), index=QUARTERS, columns=c.FACTORS)


def returns_priced_exactly(factors, betas, intercept, prices):
    """Mean returns equal intercept + betas x prices, and the factors explain the rest."""
    surprise = factors - factors.mean()
    values = intercept + betas @ prices + surprise.to_numpy() @ betas.T
    return pd.DataFrame(values, index=factors.index, columns=[f"X_{i}" for i in range(len(betas))])


def test_betas_and_prices_of_risk_are_found(factors):
    betas = np.array([[0.1, 1.0], [0.3, 0.8], [-0.1, 0.5], [0.0, 0.2]])
    excess = returns_priced_exactly(factors, betas, 0.5, np.array([7.0, 1.5]))
    result = c.tables_4_and_5(excess, factors)
    assert result["price of capital risk"] == pytest.approx(7.0)
    assert result["price of market risk"] == pytest.approx(1.5)
    assert result["intercept"] == pytest.approx(0.5)
    assert result["mean beta on capital"] == pytest.approx(betas[:, 0].mean())
    assert result["dispersion of betas on the market"] == pytest.approx(betas[:, 1].std(ddof=1))
    assert result["mean R2"] == pytest.approx(1)
    assert result["mean absolute pricing error"] == pytest.approx(0, abs=1e-9)


def test_only_a_balanced_class_drops_incomplete_quarters(factors):
    betas = RANDOM.normal(0, 1, (6, 2))
    excess = returns_priced_exactly(factors, betas, 0, np.array([1.0, 1.0]))
    excess.iloc[:10, 0] = np.nan
    assert c.tables_4_and_5(excess, factors)["quarters"] == 50
    assert c.tables_4_and_5(excess, factors, balanced=False)["quarters"] == 60
