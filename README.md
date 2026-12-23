# He-Kelly-Manela Factors Pipeline

This pipeline downloads and processes the intermediary capital risk factors from He, Kelly, and Manela (2017).

## Data Source

The data is publicly available from [Asaf Manela's website](https://asaf.manela.org/papers/hkm/intermediarycapitalrisk/).

## Reference

He, Zhiguo, Bryan Kelly, and Asaf Manela. "Intermediary asset pricing: New evidence from many asset classes." Journal of Financial Economics 126.1 (2017): 1-35.

## Outputs

- `ftsfr_he_kelly_manela_factors_monthly.parquet`: Monthly intermediary capital risk factors
- `ftsfr_he_kelly_manela_factors_daily.parquet`: Daily intermediary capital risk factors
- `ftsfr_he_kelly_manela_all.parquet`: The same two monthly factors over the paper's original sample only (1970-01 to 2012-12). It is a subset of the monthly table and holds no test assets

## License

The authors allow non-commercial use of the data free of charge, provide it without any guarantee of correctness, and
ask users to cite the paper. If you use the test assets, consider citing their original sources too.

## Usage

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/). On the first run it installs Python and every
   package, at the versions in `uv.lock`

2. Run the pipeline:
   ```bash
   uv run doit
   ```

3. View the generated documentation in `docs/index.html`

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
  by total market equity plus book debt.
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

- **Currencies.** The readme says that the risk-free rate was added back to series that were originally excess returns.
  The 12 FX portfolios appear to be excess returns without that adjustment, so subtracting `rf` from them would remove
  it twice. The means and standard deviations of `FX_07`-`FX_12` closely match the excess returns in Table 1 of Lettau,
  Maggiori and Weber (January 2013 working paper). For `FX_01`-`FX_06` the evidence is indirect.
- **Commodities.** In the monthly file, `Commod_01`-`Commod_23` are consistent with average log futures returns plus the
  risk-free rate, rather than simple returns. For most columns, a reconstruction from individual contracts matches to
  rounding in many months; for `Commod_03`, `08`, `13` and `17` the evidence is less direct. To get approximate simple
  returns, subtract `rf`, take the exponential and subtract one. The quarterly columns equal the monthly values net of
  `rf`, compounded as (1 + r), plus the quarterly `rf`.
- **Options.** The option columns (inferred: `Options_01`-`Options_09` calls and `Options_10`-`Options_18` puts, each from
  strike/index 0.90 to 1.10) appear to leave out the first trading day of each month. The
  [replication notes](https://github.com/ftsfr/options/blob/main/docs_src/replication_notes.md) in the options repository
  give the evidence.
- **CDS.** The return formula printed on p. 10 of the paper adds the spread-change term. For the protection seller it
  describes, and with the change measured as today's spread minus yesterday's, that term should be subtracted. The
  posted returns have the sign expected for a seller: for example, they are negative on average in October and November
  2008.
- **Bonds.** `US_bonds_01`-`US_bonds_10` are the Treasury portfolios, and `US_bonds_11`-`US_bonds_20` are the corporate
  ones (inferred; the file does not label them). The Treasury columns start in 1971-02 and are then blank in 12 months:
  1971-03, 1971-04, 1973-08 to 1973-10, 1974-02 to 1974-07 and 1974-11.
- **`All_*` columns.** They repeat the seven asset classes in order. Do not count them twice.

## Academic References

### Primary Paper

- **He, Kelly, and Manela (2017)** - "Intermediary Asset Pricing: New Evidence from Many Asset Classes"
  - Journal of Financial Economics 126.1 (2017): 1-35
  - DOI: [10.1016/j.jfineco.2017.08.002](https://doi.org/10.1016/j.jfineco.2017.08.002)

### Key Findings

- Shocks to intermediary capital ratios explain cross-sectional variation in expected returns
- Intermediary capital risk is procyclical
- Primary dealers act as marginal investors across asset classes
- The intermediary capital risk factor prices assets across equities, bonds, commodities, and currencies
