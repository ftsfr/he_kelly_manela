The two monthly series of `ftsfr_he_kelly_manela_factors_monthly` over the sample of the paper only, January 1970 to December 2012: the capital risk factor of He, Kelly, and Manela (2017), and the stock return of the same dealers. They are the authors' own series, from Asaf Manela's website, with unchanged values.

## Columns

One row is one series in one month.

| Column | Description |
|---|---|
| `unique_id` | `intermediary_capital_risk_factor` or `intermediary_value_weighted_investment_return` |
| `ds` | First day of the month. The value covers the whole month |
| `y` | Value of the series, as a decimal. The risk factor is a growth rate, and the other series a return |

## Before you use it

- **There are no test assets here,** in spite of the name. The authors' test assets are in the raw file that the pull downloads. Read the [replication notes](../replication_notes.md) before you use them: not all columns include the risk-free rate.
- **Do not add this to the monthly file.** It is a part of it, with the same values.
- **Move the dates before you join.** A value dated December 1 is known only at the end of December. Many other tables use the month end.
- **The risk factor was not known in real time.** One set of coefficients is used for all dates.
- **The investment return is apparently not in excess** of the risk-free rate.

## How it is built

**Capital ratio.** The authors add up the publicly traded holding companies of the primary dealers of the Federal Reserve Bank of New York. The ratio $\eta_t$ is their market value of equity over market value of equity plus book debt, at the end of the month. The data come from CRSP/Compustat and Datastream.

**Capital risk factor.** This is the part of the change in the ratio that an AR(1) does not predict, divided by the ratio of the month before:

$$
\eta_t = \rho_0 + \rho\, \eta_{t-1} + u_t, \qquad \text{factor}_t = \frac{u_t}{\eta_{t-1}}
$$

**Investment return.** This is the return of a portfolio that holds the stocks of the same firms, weighted by market value.

The documentation of `ftsfr_he_kelly_manela_factors_monthly` has the equations of the ratio and the return, and says how the two series differ.

## Reference

He, Z., B. Kelly, and A. Manela (2017). "Intermediary Asset Pricing: New Evidence from Many Asset Classes." *Journal of Financial Economics* 126(1), 1-35.
