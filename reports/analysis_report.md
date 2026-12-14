# Gold price drivers: statistical report

Data: March 2006 to November 2026, monthly. Dependent variable: gold's monthly log return (%). OLS with Newey-West (3 lags) t-statistics.

## 1. Regressions and driver weights

| Driver | Before 2022: coef (t) | LMG | Since March 2022: coef (t) | LMG | Last 10 years: coef (t) | LMG |
|---|---|---|---|---|---|---|
| Real 10-yr yield (pp) | -8.931 (-5.11) | 19.8% | -3.069 (-1.70) | 8.7% | -6.544 (-4.20) | 13.2% |
| Inflation expectations (pp) | 6.410 (2.97) | 4.1% | 17.024 (4.27) | 8.7% | 10.944 (4.33) | 3.8% |
| US dollar index (%) | -0.696 (-3.45) | 12.8% | -1.218 (-4.99) | 19.4% | -0.848 (-4.51) | 14.9% |
| S&P 500 (%) | -0.306 (-2.94) | 2.6% | -0.140 (-0.62) | 1.6% | -0.211 (-1.78) | 1.0% |
| Brent oil (%) | 0.003 (0.12) | 0.8% | -0.023 (-0.55) | 0.8% | -0.036 (-2.30) | 0.7% |
| VIX (%) | 0.002 (0.10) | 0.9% | 0.008 (0.19) | 0.5% | -0.003 (-0.17) | 0.4% |
| Last month's gold move (%) | -0.006 (-0.08) | 0.6% | 0.316 (3.29) | 10.9% | 0.314 (4.41) | 9.8% |
| Constant | 0.734 (3.55) |  | 1.342 (3.73) |  | 0.992 (3.94) |  |
| R², n | 41.5% | n = 192 | 50.5% | n = 57 | 43.8% | n = 120 |

LMG splits each period's R² among the drivers, so the LMG column sums to R².

## 2. Is there a regime break?

Chow test at March 2022: F = 3.11, p = 0.0023.

Strongest break dates in a scan of all candidates (F): May 2009 (5.62), Jun 2009 (5.53), Aug 2009 (5.40), Apr 2009 (5.37), Nov 2008 (5.37). The F values are descriptive; a sup-F scan needs Andrews critical values, not the standard F table.

## 3. Yearly gap against the pre-2022 drivers (log points)

| Year | Actual | Gap |
|---|---|---|
| 2016 | 7.3 | -0.5 |
| 2017 | 8.8 | -1.1 |
| 2018 | -1.1 | -3.5 |
| 2019 | 16.8 | +7.9 |
| 2020 | 22.8 | +2.4 |
| 2021 | -3.7 | -4.8 |
| 2022 | 0.4 | +14.1 |
| 2023 | 11.9 | +12.5 |
| 2024 | 26.8 | +30.1 |
| 2025 | 48.7 | +37.1 |
| 2026 | -12.0 | -7.0 |

## 4. Out-of-sample timing tests

Expanding window from the 61st month; targets skip one month to remove the averaging artefact. R² is measured against the historical mean return.

| Predictor | 3-month R² | 1-month R² | 3-month hit rate | 'Always up' hit rate |
|---|---|---|---|---|
| Real-yield level | +11.5% | +4.7% | 59.1% | 58.1% |
| Valuation gap vs real yields | +5.5% | +1.4% | 57.0% | 58.1% |
| Oil, this month | +1.2% | -2.0% | 57.0% | 58.1% |
| Dollar, this month | -0.5% | -0.9% | 58.1% | 58.1% |
| Last month's gold move | -1.0% | -1.2% | 58.1% | 58.1% |
| S&P 500, this month | -1.1% | -0.6% | 58.1% | 58.1% |
| All seven drivers | -1.2% | -6.5% | 56.5% | 58.1% |

Real-yield level coefficient on the next 3-month return (full sample): +2.70 (t = 3.50). The sign is the opposite of theory: high real yields were followed by gains, mostly in 2023 to 2025.

Does this month's gap against the drivers predict the next month? coef +0.110, t = 1.39, R² = 0.7%.

Does this month's gap against the drivers predict the next three months? coef +0.344, t = 1.68, R² = 1.7%.

## 5. Are the projection ranges calibrated?

With trailing 12-month volatility, plain ±1σ and ±1.96σ bands covered 63% and 91% of next-month moves (targets 68% and 95%). Calibrated multipliers: 1 month 1.11σ and 2.44σ; 3 months 1.37σ and 2.86σ (σ scaled by √3).
