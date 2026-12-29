"""
Are the authors' files read correctly, and do they say what the notes say about them?

The series are the authors' own. The tests check the units, dates and labels, that the
FTSFR datasets equal the source, and that the test assets give the tables of the paper.
"""

import numpy as np
import pandas as pd
import pytest

import compare_to_papers as c

CAPITAL = "intermediary_capital_risk_factor"
INVESTMENT = "intermediary_value_weighted_investment_return"
RATIO = "intermediary_capital_ratio"
LEVERAGE = "intermediary_leverage_ratio_squared"


@pytest.fixture(scope="module")
def monthly(data):
    """The factors from 1970 to 2018, by month."""
    return by_month(pd.read_csv(data("He_Kelly_Manela_Factors_monthly.csv")))


@pytest.fixture(scope="module")
def daily(data):
    table = pd.read_csv(data("He_Kelly_Manela_Factors_daily.csv"))
    return table.set_index(pd.to_datetime(table["yyyymmdd"].astype(str)))


@pytest.fixture(scope="module")
def assets(data):
    """The factors and test assets from 1970 to 2012, by month."""
    return by_month(pd.read_csv(data("He_Kelly_Manela_Factors_And_Test_Assets_monthly.csv")))


@pytest.fixture(scope="module")
def quarterly(data):
    return c.load_quarterly(data(c.QUARTERLY).parent)


def by_month(table):
    month = pd.to_datetime(table["yyyymm"].astype(int).astype(str), format="%Y%m")
    return table.set_index(pd.PeriodIndex(month, freq="M"))


# ---- the factors -------------------------------------------------------------------------------


def test_coverage(monthly, daily, assets):
    assert monthly.index.equals(pd.period_range("1970-01", "2018-11", freq="M"))
    assert assets.index.equals(pd.period_range("1970-01", "2012-12", freq="M"))
    assert daily.index.is_unique and daily.index.is_monotonic_increasing
    # All trading days, about 252 a year, and no weekend
    days = pd.Series(1, index=daily.index).groupby(daily.index.year).sum()
    assert days.loc[2000:2017].between(248, 253).all()
    assert (daily.index.dayofweek < 5).all()


def test_capital_ratio_is_market_equity_over_assets(monthly, daily):
    """At market value, equity is a small part of the assets of dealers. The low is in the
    first days of March 2009, at the bottom of the stock market."""
    for table in (monthly, daily):
        assert table[RATIO].between(0.01, 0.20).all()
    assert daily[RATIO].idxmin() == pd.Timestamp("2009-03-09")
    # Leverage is one over the ratio. The posted ratio has four decimals
    assert (1 / monthly[RATIO] ** 2 / monthly[LEVERAGE] - 1).abs().max() < 0.005


def innovations_that_the_factor_implies(table):
    """The part of the ratio that the factor does not call a surprise: a + b x lagged ratio."""
    lagged = table[RATIO].shift()
    expected = (table[RATIO] - table[CAPITAL] * lagged).iloc[1:]
    fit = np.polyfit(lagged.iloc[1:], expected, 1)
    return fit, (expected - np.polyval(fit, lagged.iloc[1:])).abs()


def test_risk_factor_is_the_scaled_innovation_of_an_ar1(monthly, daily):
    """Paper, section 3.1.1. One pair of coefficients fits every month but January 2013, when
    the source changes, and one pair fits every day."""
    (slope, _), error = innovations_that_the_factor_implies(daily)
    assert 0.99 < slope < 1 and error.max() < 1e-12
    (slope, _), error = innovations_that_the_factor_implies(monthly.drop(pd.Period("2013-01")))
    assert 0.97 < slope < 0.99
    # Rounding to four decimals allows this much. February 2013 has lost its lag above
    assert error.drop(pd.Period("2013-02")).max() < 3e-4


def test_known_months(monthly, assets):
    """The worst months for dealers: the crash of 1987, the Russian default, and 2008."""
    assert set(monthly[CAPITAL].nsmallest(5).index.astype(str)) >= {"1987-10", "1998-08", "2008-10"}
    assert monthly[INVESTMENT].idxmin() == pd.Period("1987-10")
    assert monthly[INVESTMENT].min() == pytest.approx(-0.281, abs=0.001)
    # Dealers are stocks, so they move with the market
    assert monthly[INVESTMENT].corr(assets["mkt_rf"]) > 0.75


def test_daily_returns_compound_to_the_monthly_ones(monthly, daily):
    """From 2013 on both files come from Bloomberg. Before, only the daily one does."""
    ours = (1 + daily[INVESTMENT]).groupby(daily.index.to_period("M")).prod() - 1
    gap = (ours - monthly[INVESTMENT]).abs()
    assert gap["2013":"2018-10"].max() < 1e-9
    assert gap[:"2012"].mean() > 0.01


@pytest.mark.parametrize(
    "name,source",
    [
        ("ftsfr_he_kelly_manela_factors_monthly", "He_Kelly_Manela_Factors_monthly.csv"),
        ("ftsfr_he_kelly_manela_factors_daily", "He_Kelly_Manela_Factors_daily.csv"),
        ("ftsfr_he_kelly_manela_all", "He_Kelly_Manela_Factors_And_Test_Assets_monthly.csv"),
    ],
)
def test_datasets_equal_the_source(data, name, source):
    ours = pd.read_parquet(data(f"{name}.parquet"))
    assert list(ours.columns) == ["unique_id", "ds", "y"]
    assert not ours.duplicated(["unique_id", "ds"]).any() and ours["y"].notna().all()
    raw = pd.read_csv(data(source))
    stamp = raw.iloc[:, 0].astype(int).astype(str)
    raw.index = pd.to_datetime(stamp, format="%Y%m%d" if stamp.str.len().iloc[0] == 8 else "%Y%m")
    assert set(ours["unique_id"]) == {CAPITAL, INVESTMENT}
    for factor in (CAPITAL, INVESTMENT):
        ours_only = ours[ours["unique_id"] == factor].set_index("ds")["y"]
        pd.testing.assert_series_equal(
            ours_only, raw[factor].dropna(), check_names=False, check_exact=True
        )


# ---- the test assets ------------------------------------------------------------------------------


def test_posted_data_give_tables_4_and_5(quarterly):
    """All seven asset classes, and all 124 portfolios together."""
    gap = (c.compute_tables(quarterly)[c.CLASSES] - c.PAPER).abs()
    prices = ["price of capital risk", "price of market risk"]
    assert gap.drop(prices).max().max() < 0.0051  # the rounding of the paper
    assert gap.loc[prices].max().max() < 0.015  # the data are rounded too


def test_what_depends_on_the_riskless_rate_of_currencies(quarterly):
    """The numbers in the notes: the test of currencies keeps its price of risk, because the
    riskless rate shifts all 12 portfolios alike, and the test of all classes does not."""
    tables = c.compute_tables(quarterly)
    capital = tables.loc["price of capital risk"]
    assert capital["FX as posted"] == pytest.approx(capital["FX"])
    assert capital["All, FX as posted"] == pytest.approx(7.57, abs=0.01)
    assert tables.loc["mean excess return", "FX as posted"] == pytest.approx(0.38, abs=0.01)


def test_all_columns_repeat_the_seven_classes(assets):
    every = c.asset_class(assets, "All")
    classes = pd.concat([c.asset_class(assets, name) for name in c.CLASSES[:-1]], axis=1)
    assert classes.shape[1] == every.shape[1] == 124
    np.testing.assert_array_equal(every.to_numpy(), classes.to_numpy())


def compounded(assets, quarterly, name, net):
    """Largest gap between the quarterly columns and the monthly ones, compounded directly or
    net of the riskless rate."""
    returns = c.asset_class(assets, name)
    if net:
        returns = returns.sub(assets["rf"], axis=0)
    groups = (1 + returns).groupby(returns.index.asfreq("Q"))
    ours = groups.agg(lambda x: x.prod(min_count=3)) - 1
    if net:
        ours = ours.add(quarterly["rf"], axis=0)
    return (ours - c.asset_class(quarterly, name)).abs().max().max()


@pytest.mark.parametrize(
    "name,net",
    [
        ("FF25", False),
        ("US_bonds", False),
        ("Options", False),
        ("FX", False),
        ("Sov_bonds", True),
        ("Commod", True),
    ],
)
def test_how_the_quarterly_file_was_made(assets, quarterly, name, net):
    """
    The authors added the riskless rate to sovereign bonds and commodities: only without it do
    the months compound to the quarters. Currencies are not in this group. (For CDS the riskless
    rate is too low after 2001 to tell.)
    """
    rounding = 0.00025
    assert compounded(assets, quarterly, name, net) < rounding
    assert compounded(assets, quarterly, name, not net) > 4 * rounding


def test_currencies_look_like_excess_returns(assets):
    """A return that includes the interest of a dollar investor should be near the T-bill rate
    or above it. The posted ones are far below, so they are most likely excess returns."""
    currencies = c.asset_class(assets, "FX").dropna().mean(axis=1)
    gap = currencies - assets["rf"].reindex(currencies.index)
    assert gap.mean() / (gap.std() / len(gap) ** 0.5) < -3
    assert currencies.mean() > 0


def test_treasury_and_corporate_bonds(assets):
    """The first ten move little and gain in October 2008, when investors fled to Treasuries.
    The other ten lose, as corporate bonds did."""
    bonds = c.asset_class(assets, "US_bonds")
    october = bonds.loc["2008-10"].to_numpy().ravel()
    assert (october[:10] > 0).all() and (october[10:] < -0.02).all()
    assert bonds.iloc[:, :10].std().is_monotonic_increasing  # maturities rise


def test_riskiest_cds_portfolio_loses_little_in_october_2008(assets):
    """Portfolio 20 has the widest spreads, and yet loses less than 11 to 19. See the notes."""
    october = c.asset_class(assets, "CDS").loc["2008-10"].to_numpy().ravel()
    assert october[-1] > october[10:19].max()
    assert october[10:19].mean() < -0.04
