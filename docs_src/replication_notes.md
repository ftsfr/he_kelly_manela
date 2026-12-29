# Replication notes: the He-Kelly-Manela factors

The method in detail, comparisons with the papers, and limits of the data. For how to get the data, see the [README](../README.md).

## Factors Included

Each table holds two series. Both are decimals (0.01 is 1%).

- `intermediary_capital_risk_factor`: AR(1) innovation in the primary dealers' market capital ratio, divided by the lagged ratio (a growth rate, not a level)
- `intermediary_value_weighted_investment_return`: Value-weighted equity return on the primary dealers' holding companies (apparently not net of the risk-free rate)

The posted files also hold two level series, `intermediary_capital_ratio` and
`intermediary_leverage_ratio_squared`. They are left out of the tables on purpose: the tables feed a
forecasting panel, the squared leverage ratio (between about 30 and 4,700) would dominate it by scale, and the
capital ratio is a persistent level rather than a return-like series. Both are in the raw CSV files in `_data`.

## How the Factors Are Built, and What to Watch For

This pipeline reformats the authors' posted series. It does not rebuild them.

- **Capital ratio** (paper, section 3.1.1): total market equity of the primary dealers' holding companies, divided
  by total market equity plus book debt. The authors' readme defines book debt as book assets minus book equity.
- **Capital risk factor**: the innovation from an AR(1) of the ratio, divided by the lagged ratio. One
  fixed set of AR(1) coefficients is used for all dates, not updated through time, so the factor was not known in
  real time. The monthly file keeps the paper's coefficients after 2012. The daily factor uses different ones, close to
  those we get from the full daily sample.
- **Dates**: monthly rows are stamped with the first day of the month (`ds` = 2012-12-01 for December 2012), but the
  value covers the whole month and is known only at its end. Several other ftsfr tables use month-end dates, so
  convert one of them before joining on `ds`.
- **Change of source in 2013**: through 2012 the monthly series comes from CRSP/Compustat and Datastream, and from
  January 2013 from Bloomberg. The January 2013 factor (0.068) uses Bloomberg's own December 2012 ratio (0.0459) as
  its lag, so it is right as posted. Computing it from the posted monthly ratios (0.0490, then 0.0492) mixes the two
  sources and gives about 0.001.
- **Daily series**: Bloomberg throughout. Its capital ratio does not match the monthly file before 2013. The daily
  factor jumps on some days, often quarter ends, when the balance-sheet inputs appear to be updated: on 2007-06-29 it
  is -14%, while the investment return is -0.3%.
- **End of the data**: the files used here end in November 2018 (monthly) and on 2018-12-11 (daily). The authors note
  that the last quarter is preliminary.

## Notes on the Authors' Posted Test-Asset File

`He_Kelly_Manela_Factors_And_Test_Assets_monthly.csv` (and its quarterly version) is downloaded with the factors. These
notes are for people who use that raw file. They are our own observations, from comparing the file with published
sources and with our own reconstructions. The Parquet files written by this pipeline hold no test assets.

- **Which columns include the risk-free rate.** The readme says that the risk-free rate was added back to series that
  were originally excess returns. That fits `Sov_bonds_*`, `CDS_*` and `Commod_*`. For sovereign bonds and commodities
  the quarterly file shows it: the monthly returns compound to the quarterly ones only if the monthly `rf` is taken out
  first and the quarterly `rf` is added at the end. For CDS the rate is too low after 2001 to tell from this file, but
  the [cds_returns](https://github.com/ftsfr/cds_returns/blob/main/docs_src/replication_notes.md) notes compare the
  returns with a replication.
- **Currencies are most likely excess returns, without `rf`.** Their quarterly columns are the monthly ones, compounded
  as they are. The average of the 12 portfolios is 0.12% a month, while the risk-free rate was 0.46%. The gap is 3.3
  standard errors. A dollar investor who received foreign interest would have earned 1% a quarter less than on T-bills,
  over 34 years. The means and standard deviations of `FX_07`-`FX_12` also match the excess returns in Table 1 of
  Lettau, Maggiori and Weber (January 2013 working paper), and the returns match excess returns, not total returns,
  that we compute from forwards (see the
  [foreign_exchange](https://github.com/ftsfr/foreign_exchange/blob/main/docs_src/replication_notes.md) notes). If this
  is right, subtracting `rf` from them removes it twice, and Table 4 of the paper does so (see below).
- **The currency columns have no labels.** `FX_07`-`FX_12` appear to be sorted on interest rates and `FX_01`-`FX_06` on
  momentum. A carry factor from forward rates has a correlation of 0.53 with `FX_11` less `FX_07`, and 0.01 with `FX_06`
  less `FX_01`. For a momentum factor it is the other way round: 0.02 and 0.44 (same notes).
- **Commodities.** In the monthly file, `Commod_01`-`Commod_23` are consistent with average log futures returns plus the
  risk-free rate, rather than simple returns. For most columns, a reconstruction from individual contracts matches to
  rounding in many months; for `Commod_03`, `08`, `13` and `17` the evidence is less direct. To get approximate simple
  returns, subtract `rf`, take the exponential and subtract one. The average log return of several contracts is below
  the return of a portfolio of them, by about 0.3 percentage points a month in the
  [commodities](https://github.com/ftsfr/commodities/blob/main/docs_src/replication_notes.md) replication. The quarterly columns equal the monthly values net of
  `rf`, compounded as (1 + r), plus the quarterly `rf`.
- **Options.** The option columns (inferred: `Options_01`-`Options_09` calls and `Options_10`-`Options_18` puts, each from
  strike/index 0.90 to 1.10) appear to leave out the first trading day of each month. The
  [replication notes](https://github.com/ftsfr/options/blob/main/docs_src/replication_notes.md) in the options repository
  give the evidence.
- **CDS.** The return formula printed on p. 10 of the paper adds the spread-change term. For the protection seller it
  describes, and with the change measured as today's spread minus yesterday's, that term should be subtracted. The
  posted returns have the sign expected for a seller: for example, they are negative on average in October and November
  2008.
- **The riskiest CDS portfolios may leave out large losses.** The mean correlation of the posted returns with our own
  portfolios is 0.89, but ours have larger losses: the volatility of our `CDS_20` is 1.7 times the posted one. We get close
  to the posted volatility only if some losses are left out, for example with quotes above a spread of 6%. The paper does not
  mention such a rule. We infer it from the returns, and another version of the Markit data could have the same effect. See the
  [replication notes](https://github.com/ftsfr/cds_returns/blob/main/docs_src/replication_notes.md#comparison-with-he-kelly-and-manela-2017)
  of cds_returns.
- **Bonds.** `US_bonds_01`-`US_bonds_10` are the Treasury portfolios, and `US_bonds_11`-`US_bonds_20` are the corporate
  ones (inferred; the file does not label them). The Treasury columns start in 1971-02 and are then blank in 12 months:
  1971-03, 1971-04, 1973-08 to 1973-10, 1974-02 to 1974-07 and 1974-11.
- **`All_*` columns.** They repeat the seven asset classes in order. Do not count them twice.

## Tables 4 and 5 of the Paper, From the Posted Data

`src/compare_to_papers.py` runs the two regressions of the paper on the quarterly file: betas on the capital risk factor
and the market for each portfolio, then the prices of risk from one cross-section for each quarter. As in the paper,
`rf` is subtracted from every column. All 14 rows that we compute agree with the printed ones for all seven asset
classes and for all 124 portfolios together. The largest gap is 0.011, for the price of capital risk of currencies
(19.37 in the paper). We do not compute the t-statistics, the p-values, the MAPE-R and the RRA. The main rows, in
percent a quarter:

| | FF25 | US bonds | Sov. bonds | Options | CDS | Commod. | FX | All |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Mean excess return | 2.18 | 0.72 | 1.97 | 1.11 | 0.28 | 0.37 | -1.01 | 0.82 |
| Price of capital risk | 6.88 | 7.56 | 7.05 | 22.42 | 11.08 | 7.31 | 19.38 | 9.35 |
| Price of market risk | 1.19 | 1.43 | 1.24 | 2.81 | 1.11 | -0.56 | 10.13 | 1.49 |
| Intercept | 0.48 | 0.41 | 0.34 | -1.11 | -0.39 | 1.15 | -0.94 | 0.00 |
| Cross-sectional R2 | 0.53 | 0.84 | 0.81 | 0.99 | 0.67 | 0.25 | 0.53 | 0.71 |

**What if the currency columns are excess returns already?** Without the subtraction of `rf` for currencies:

| | As in the paper | Without it |
|---|---:|---:|
| FX: mean excess return | -1.01 | 0.38 |
| FX: intercept | -0.94 | 0.60 |
| FX: price of capital risk | 19.38 | 19.38 |
| All: price of capital risk | 9.35 | 7.57 |
| All: cross-sectional R2 | 0.71 | 0.58 |

The price of risk in the currency test itself does not change, because `rf` shifts all 12 portfolios alike. The test of
all classes together does change. These are point estimates, without standard errors.

## Tests

`uv run doit test` runs the tests in `tests/`, in a few seconds. Tests that need the data are skipped if the files are
missing.

- `test_tables.py` checks the regressions on made-up returns with known answers.
- `test_data.py` checks the dates, units and known months of the factors, and that the datasets equal the authors' files.
  It also checks the statements above about the test assets, and Tables 4 and 5.

## Papers

### Primary Paper

- **He, Kelly, and Manela (2017)** - "Intermediary Asset Pricing: New Evidence from Many Asset Classes"
  - Journal of Financial Economics 126.1 (2017): 1-35
  - DOI: [10.1016/j.jfineco.2017.08.002](https://doi.org/10.1016/j.jfineco.2017.08.002)

### Key Findings

- Shocks to intermediary capital ratios explain cross-sectional variation in expected returns
- Intermediary capital risk is procyclical
- Primary dealers act as marginal investors across asset classes
- The intermediary capital risk factor prices assets across equities, bonds, commodities, and currencies
