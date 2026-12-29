"""
Compute Tables 4 and 5 of He, Kelly and Manela (2017) from the data that the authors post.

Writes `_output/hkm_tables_4_and_5.csv`: the printed numbers next to ours, for the seven
asset classes and for all of them together. The table shows that the file is read as the
authors read it. Two more columns do not subtract the riskless rate from currencies (see
docs_src/replication_notes.md).
"""

import numpy as np
import pandas as pd

import chartbook

BASE_DIR = chartbook.env.get_project_root()
DATA_DIR = BASE_DIR / "_data"
OUTPUT_DIR = BASE_DIR / "_output"

QUARTERLY = "He_Kelly_Manela_Factors_And_Test_Assets.csv"
FACTORS = ["intermediary_capital_risk_factor", "mkt_rf"]
CLASSES = ["FF25", "US_bonds", "Sov_bonds", "Options", "CDS", "Commod", "FX", "All"]

# The printed tables, in percent a quarter. t-statistics are left out.
PAPER = pd.DataFrame(
    {
        "mean excess return": [2.18, 0.72, 1.97, 1.11, 0.28, 0.37, -1.01, 0.82],
        "dispersion of mean excess returns": [0.70, 0.39, 1.13, 1.47, 0.52, 1.70, 0.82, 1.40],
        "mean beta on capital": [0.07, 0.03, 0.22, -0.01, 0.06, -0.09, -0.08, 0.01],
        "dispersion of betas on capital": [0.11, 0.04, 0.14, 0.05, 0.04, 0.10, 0.03, 0.11],
        "mean beta on the market": [1.02, 0.06, 0.09, 0.83, 0.04, 0.27, 0.15, 0.41],
        "dispersion of betas on the market": [0.30, 0.07, 0.12, 0.11, 0.03, 0.26, 0.04, 0.44],
        "mean R2": [0.78, 0.09, 0.30, 0.79, 0.63, 0.04, 0.04, 0.42],
        "price of capital risk": [6.88, 7.56, 7.04, 22.41, 11.08, 7.31, 19.37, 9.35],
        "price of market risk": [1.19, 1.42, 1.24, 2.82, 1.11, -0.55, 10.14, 1.49],
        "intercept": [0.48, 0.41, 0.34, -1.11, -0.39, 1.15, -0.94, -0.00],
        "cross-sectional R2": [0.53, 0.84, 0.81, 0.99, 0.67, 0.25, 0.53, 0.71],
        "mean absolute pricing error": [0.34, 0.13, 0.32, 0.14, 0.18, 1.15, 0.44, 0.63],
        "assets": [25, 20, 6, 18, 20, 23, 12, 124],
        "quarters": [172, 148, 65, 103, 47, 105, 135, 172],
    },
    index=CLASSES,
).T


def load_quarterly(data_dir=DATA_DIR):
    """The authors' quarterly file, indexed by quarter. Returns are decimals."""
    table = pd.read_csv(data_dir / QUARTERLY)
    quarter = table["yyyyq"].astype(int).astype(str)
    return table.set_index(pd.PeriodIndex(quarter.str[:4] + "Q" + quarter.str[4:], freq="Q"))


def asset_class(table, name):
    """The columns of one asset class, such as FX_01 to FX_12."""
    return table.filter(regex=rf"^{name}_\d+$")


def _regress(y, x):
    """Coefficients with the intercept first, and R2."""
    x = np.column_stack([np.ones(len(x)), x])
    coefficients = np.linalg.lstsq(x, y, rcond=None)[0]
    return coefficients, 1 - (y - x @ coefficients).var() / y.var()


def tables_4_and_5(excess, factors, balanced=True):
    """
    The rows of both tables for one set of portfolios. Inputs are in percent.

    Betas come from one time-series regression for each portfolio. The prices of risk are
    the mean coefficients of one cross-sectional regression for each quarter. As in the
    authors' code, a class keeps only the quarters in which all its portfolios have a
    return (`balanced`), and the test of all classes together keeps every quarter.
    """
    if balanced:
        excess = excess.dropna()
    factors = factors.loc[excess.index]
    fits = [_regress(y.dropna().to_numpy(), factors.loc[y.dropna().index]) for _, y in excess.items()]
    betas = np.array([coefficients[1:] for coefficients, _ in fits])
    prices = []
    for returns in excess.to_numpy():
        there = ~np.isnan(returns)
        prices.append(_regress(returns[there], betas[there])[0])
    prices = np.mean(prices, axis=0)
    means = excess.mean().to_numpy()
    predicted = prices[0] + betas @ prices[1:]
    values = [
        means.mean(),
        means.std(ddof=1),
        betas[:, 0].mean(),
        betas[:, 0].std(ddof=1),
        betas[:, 1].mean(),
        betas[:, 1].std(ddof=1),
        np.mean([r2 for _, r2 in fits]),
        prices[1],
        prices[2],
        prices[0],
        predicted.var() / means.var(),
        np.abs(means - predicted).mean(),
        len(means),
        len(excess),
    ]
    return pd.Series(values, index=PAPER.index)


def compute_tables(table):
    """Both tables, and two columns that do not subtract the riskless rate from currencies."""
    factors = table[FACTORS] * 100
    excess = {name: asset_class(table, name).sub(table["rf"], axis=0) * 100 for name in CLASSES}
    result = {
        name: tables_4_and_5(excess[name], factors, balanced=name != "All") for name in CLASSES
    }
    excess["FX"] = asset_class(table, "FX") * 100
    result["FX as posted"] = tables_4_and_5(excess["FX"], factors)
    every = pd.concat([excess[name] for name in CLASSES[:-1]], axis=1)
    result["All, FX as posted"] = tables_4_and_5(every, factors, balanced=False)
    return pd.DataFrame(result)


def main():
    computed = compute_tables(load_quarterly())
    both = pd.concat({"paper": PAPER, "posted data": computed}, axis=1)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    both.round(4).to_csv(OUTPUT_DIR / "hkm_tables_4_and_5.csv")
    print(computed.round(2).to_string())
    print("\nLargest gap to the paper:", (computed[CLASSES] - PAPER).abs().max().max().round(3))


if __name__ == "__main__":
    main()
