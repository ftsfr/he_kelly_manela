# He-Kelly-Manela Factors

The intermediary capital risk factors that He, Kelly, and Manela (2017) publish, monthly from 1970 and daily from 2000, to the end of 2018.

**Replication.** These are the authors' own series, with their values unchanged (see the [replication notes](docs_src/replication_notes.md#how-the-factors-are-built-and-what-to-watch-for)).

## What you get

| File in `_data/` | Content |
|---|---|
| `ftsfr_he_kelly_manela_factors_monthly.parquet` | Monthly factors, January 1970 to November 2018 |
| `ftsfr_he_kelly_manela_factors_daily.parquet` | Daily factors, January 2000 to December 11, 2018 |
| `ftsfr_he_kelly_manela_all.parquet` | The monthly factors over the paper's sample only, 1970 to 2012 |

Columns: `unique_id`, `ds` (date) and `y` (decimal). Each file has two series: `intermediary_capital_risk_factor` and `intermediary_value_weighted_investment_return`.

## Quickstart

You need [uv](https://docs.astral.sh/uv/getting-started/installation/). No account is required.

```bash
uv tool install chartbook-cli  # once, for every project
git clone https://github.com/ftsfr/he_kelly_manela.git
cd he_kelly_manela
uv run doit
```

The files are written to `_data/`, and a site with charts and documentation to `docs/index.html`.

### Check that your data match ours

To match the data used on the current version of the FTSFR website, run:

```bash
uv run chartbook lock --check
```

It compares your files with the hashes in `chartbook.lock`. They match if every line has a ✓: `exact match`, or
`rows match through <date>` if your pull has newer rows. A ✗ names the dates that differ, for example because the source
has revised its data.

## Before you use the data

- **Monthly rows are dated on the first day of the month,** but the value covers the whole month. Several other FTSFR files use month-end dates, so convert one of them before you join.
- **The risk factor was not known in real time.** It uses one set of coefficients for all dates.
- **The source changes in January 2013** from CRSP/Compustat and Datastream to Bloomberg. The daily series uses Bloomberg throughout and does not match the monthly one before 2013.
- **The authors call the last quarter preliminary.**
- **The authors' test assets are not in these files.** If you use their raw file, read the notes first.

## Method

The pipeline puts the authors' posted series in the FTSFR format and does not rebuild them. The risk factor is the unexpected change in the market capital ratio of the primary dealers' holding companies, divided by the ratio of the period before. The investment return is the value-weighted equity return of those companies.

## Data sources

- **[Asaf Manela's website](https://asaf.manela.org/papers/hkm/intermediarycapitalrisk/).** The authors allow non-commercial use free of charge, without any guarantee of correctness, and ask users to cite the paper.

## References

- He, Z., B. Kelly, and A. Manela (2017). "Intermediary Asset Pricing: New Evidence from Many Asset Classes." *Journal of Financial Economics* 126(1), 1-35.

## More

- [Documentation of each file](docs_src/dataframes/): what it holds and how it is computed
- [Replication notes](docs_src/replication_notes.md): the method in detail, comparisons with the papers, and limits of the data
