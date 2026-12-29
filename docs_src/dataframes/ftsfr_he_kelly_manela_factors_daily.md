Two daily series on the health of the largest dealers in US financial markets, January 3, 2000 to December 11, 2018: the capital risk factor of He, Kelly, and Manela (2017), and the stock return of the same dealers. They are the authors' own series, from Asaf Manela's website, with unchanged values.

## Columns

One row is one series on one trading day.

| Column | Description |
|---|---|
| `unique_id` | `intermediary_capital_risk_factor` or `intermediary_value_weighted_investment_return` |
| `ds` | Trading day |
| `y` | Value of the series, as a decimal. The risk factor is a growth rate, and the other series a return |

## Before you use it

- **The risk factor jumps on some days, often at the end of a quarter,** when the balance sheets appear to be updated. On June 29, 2007 it is -14%, while the dealers' stocks lost 0.3%.
- **It does not match the monthly file before 2013.** The daily data come from Bloomberg throughout, and the monthly ones only from January 2013.
- **It was not known in real time.** One set of coefficients is used for all dates.
- **The authors call the last quarter preliminary.**
- **The investment return is apparently not in excess** of the risk-free rate.

## How it is built

**Dealers.** The firms are the publicly traded holding companies of the primary dealers of the Federal Reserve Bank of New York.

**Capital ratio.** With $E_i$ the market value of equity of firm $i$, $A_i$ its book assets and $B_i$ its book equity, the authors compute for each day:

$$
\eta_t = \frac{\sum_i E_{i,t}}{\sum_i \left( E_{i,t} + A_{i,t} - B_{i,t} \right)}
$$

**Capital risk factor.** This is the part of the change in the ratio that an AR(1) does not predict, divided by the ratio of the day before:

$$
\eta_t = \rho_0 + \rho\, \eta_{t-1} + u_t, \qquad \text{factor}_t = \frac{u_t}{\eta_{t-1}}
$$

The posted data imply $\rho \approx 0.9992$. This is not the monthly coefficient of the paper. It is close to what we get from the full daily sample. The factor is almost the daily growth rate of the ratio.

**Investment return.** This is the return of a portfolio that holds the stocks of the same firms, weighted by market value. An investor could earn it. The risk factor is not a return: it also moves when dealers issue shares or change their debt.

**What we do.** We put the two series in one table. We leave out the capital ratio itself and squared leverage, $(1/\eta_t)^2$. They are levels and not returns, and they are in the authors' files.

The [replication notes](../replication_notes.md) have more on the two sources.

## Reference

He, Z., B. Kelly, and A. Manela (2017). "Intermediary Asset Pricing: New Evidence from Many Asset Classes." *Journal of Financial Economics* 126(1), 1-35.
