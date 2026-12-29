Two monthly series on the health of the largest dealers in US financial markets, January 1970 to November 2018: the capital risk factor of He, Kelly, and Manela (2017), and the stock return of the same dealers. They are the authors' own series, from Asaf Manela's website, with unchanged values.

## Columns

One row is one series in one month.

| Column | Description |
|---|---|
| `unique_id` | `intermediary_capital_risk_factor` or `intermediary_value_weighted_investment_return` |
| `ds` | First day of the month. The value covers the whole month |
| `y` | Value of the series, as a decimal. The risk factor is a growth rate, and the other series a return |

## Before you use it

- **Move the dates before you join.** A value dated December 1 is known only at the end of December. Many other tables use the month end.
- **The risk factor was not known in real time.** One set of coefficients, the one of the paper, is used for all dates.
- **The source changes in January 2013,** from CRSP/Compustat and Datastream to Bloomberg. The authors call the last quarter preliminary.
- **The investment return is apparently not in excess** of the risk-free rate.

## How it is built

**Dealers.** The firms are the primary dealers of the Federal Reserve Bank of New York, such as Goldman Sachs and JP Morgan. The data are those of their publicly traded holding companies.

**Capital ratio.** The authors add up all dealers at the end of each month. With $E_i$ the market value of equity of firm $i$, $A_i$ its book assets and $B_i$ its book equity, the ratio is equity over equity plus debt:

$$
\eta_t = \frac{\sum_i E_{i,t}}{\sum_i \left( E_{i,t} + A_{i,t} - B_{i,t} \right)}
$$

**Capital risk factor.** This is the part of the change in the ratio that an AR(1) does not predict, divided by the ratio of the month before:

$$
\eta_t = \rho_0 + \rho\, \eta_{t-1} + u_t, \qquad \text{factor}_t = \frac{u_t}{\eta_{t-1}}
$$

A positive value means that dealers have more capital than expected. The posted data imply $\rho \approx 0.983$, so the factor is close to the growth rate of the ratio.

**Investment return.** This is the return of a portfolio that holds the stocks of the same firms, weighted by market value:

$$
R_t = \sum_i \frac{E_{i,t-1}}{\sum_j E_{j,t-1}} R_{i,t}
$$

It is a return that an investor could earn. The risk factor is not: it also moves when dealers issue shares or change their debt. The two have a correlation of 0.92.

**What we do.** We put the two series in one table. We leave out the capital ratio itself and squared leverage, $(1/\eta_t)^2$. They are levels and not returns, and they are in the authors' files.

## How close it is to the paper

The values are the authors'. The posted data also give Tables 4 and 5 of the paper: see the [replication notes](../replication_notes.md).

## Reference

He, Z., B. Kelly, and A. Manela (2017). "Intermediary Asset Pricing: New Evidence from Many Asset Classes." *Journal of Financial Economics* 126(1), 1-35.
