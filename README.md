# What moves the gold price?

**An interactive, transparent model of the world gold price: what drives it, how the drivers changed after 2022 and during the 2026 Iran war, and what that means for anyone buying or selling gold.**

**[Open the live explorer](https://khawar89.github.io/gold-price-drivers/)**

[![The explorer's opening screen: gold price since 2016 with events marked, and the 10-year real yield below it](assets/hero.png)](https://khawar89.github.io/gold-price-drivers/)

Gold peaked at $5,502 an ounce on 29 January 2026 and fell to about $3,770 by mid-December, down 31%, during a year in which a war involving a major oil producer would normally have lifted it. This project explains why, using 20 years of public monthly data and models simple enough to check by hand. Every number on the page is recomputed in the browser from the embedded data, and a GitHub Action refreshes the data every month. The page has light, dark and automatic themes (switch at the top right) and works on phones.

*Educational analysis, not investment advice.*

---

## Contents

- [Key findings](#key-findings)
- [The question this project answers](#the-question-this-project-answers)
- [What is in the explorer](#what-is-in-the-explorer)
- [Using the monthly check-in](#using-the-monthly-check-in)
- [Method](#method)
- [Results tables](#results-tables)
- [Assumptions and limitations](#assumptions-and-limitations)
- [Reproduce or update](#reproduce-or-update)
- [Repository structure](#repository-structure)
- [Sources and references](#sources-and-references)
- [Citation and licence](#citation-and-licence)

---

## Key findings

Data from January 2006 to November 2026, monthly averages.

1. **The dollar and interest rates move gold; the stock market does not.** Seven drivers together explain about 42% of gold's monthly variation before 2022 and 51% since. Before 2022 the 10-year real (TIPS) yield carried the largest weight (20% of variation). Since March 2022 the US dollar index carries the largest (19%), followed by momentum (11%), inflation expectations (9%) and real yields (9%).

2. **The link to US stocks is weak and changes sign.** The correlation of monthly gold and S&P 500 returns was −0.06 before 2022 and +0.20 since. Rolling correlations swing between about −0.5 and +0.5. Stocks are not a reliable guide to gold.

3. **In 2022 central banks lifted gold above its old real-yield anchor.** From 2006 to 2021, the log of the inflation-adjusted gold price tracked the real yield closely (R² 78%). After Russia's reserves were frozen in 2022, central banks bought more than 1,000 tonnes a year from 2022 to 2024 (World Gold Council). Real yields rose, but gold rose further. In November 2026 gold traded about 253% above the price the old relationship implies. Measured against the pre-2022 driver weights, gold beat its drivers by 14, 13, 30 and 37 log points in 2022 to 2025, then fell 7 points short in 2026. A Chow test confirms the March 2022 break (F = 3.1, p = 0.002).

4. **The Iran war hurt gold through interest rates, not fear.** The war began in late February 2026. Brent's monthly average rose from $71 in February to $117 in April. Higher oil raised inflation expectations; markets moved from expecting four Fed cuts in 2026 to one, and the Fed raised rates on 9 December 2026. Higher real yields and a stronger dollar, the two largest negative drivers, outweighed any safe-haven demand. In six wars since 1990, oil reacted far more than gold, and gold's path afterwards depended on rates.

5. **No model here can time a trade, but the size of the next move is forecastable.** Re-estimated every month since 2011 using only data available at the time, no predictor beat the historical average in a useful way: the best one-month out-of-sample R² was about 5%, and direction hit rates were no better than assuming gold goes up. Volatility clusters, so the explorer gives calibrated ranges instead of a direction: one-month bands built from past volatility, widened to achieve 68% and 95% coverage out of sample.

---

## The question this project answers

The starting question was *"Is gold correlated with the US stock market, and what drives it?"* A correlation with stocks cannot guide buying or selling, so the project answers a sharper question:

> Which forces move the world gold price, how strongly, and over what horizon; how did they change after 2022 and during the 2026 Iran war; and since nobody can predict next month, which buying and selling rules still hold up?

---

## What is in the explorer

| Section | What it shows | What you can do |
|---|---|---|
| Hero chart | Gold since 2006 with major events, and any driver on its own panel below | Switch the window (5, 10, 20 years) and the driver |
| Monthly check-in | Which drivers helped or hurt gold since last month, and a calibrated 1- and 3-month price range in USD and QAR per gram | Enter today's values, save them, and compare next month against your own record |
| The weights | Each driver's share of gold's monthly variation (LMG), and the sensitivity to a typical move with Newey-West strength labels | Re-estimate the model for any period from 2006 |
| How the weights shifted | Before-2022 against since-2022 weights for each driver | |
| Gold and stocks | Rolling correlation of gold with each driver | Change the driver and the window (12, 24, 36 months) |
| The 2022 break | Gold against the price implied by real yields alone, a scatter of the break, and each year's gap against the pre-2022 drivers | Toggle between time series and scatter |
| The Iran war | The transmission chain, a month-by-month attribution of the last 12 months, and six wars compared | Switch between pre- and post-2022 weights |
| Simulator | Gold's model-implied move for any combination of driver moves | Replay real months (March 2020, March 2022, March, June, October 2026) or test scenarios |
| Timing | Out-of-sample skill of each predictor | |
| Rules, Learn, Assumptions | Buying rules, a watch list, the economics of each driver, a glossary, and a critique of every assumption | |

<p align="center">
<img src="assets/weights-shift.png" alt="Dumbbell chart: each driver's share of gold's monthly variation before and since 2022" width="100%">
</p>

<p align="center">
<img src="assets/break-scatter.png" alt="Scatter of real yield against real gold price, with post-2022 points far above the 2006 to 2021 fit, and yearly gaps against the pre-2022 drivers" width="100%">
</p>

<p align="center">
<img src="assets/war.png" alt="Iran war section: transmission chain, monthly attribution of gold's moves, and gold and oil around six wars" width="100%">
</p>

---

## Using the monthly check-in

The page cannot fetch live prices (browsers block cross-site data requests), so the check-in opens with the latest values from the last data refresh and links each input to its source.

1. Enter today's gold price, US dollar index (DXY), 10-year real yield ([FRED DFII10](https://fred.stlouisfed.org/series/DFII10)), 10-year breakeven ([FRED T10YIE](https://fred.stlouisfed.org/series/T10YIE)), S&P 500, Brent and VIX. The gold volatility index ([GVZ](https://fred.stlouisfed.org/series/GVZCLS)) is optional and gives the most up-to-date range.
2. Read which drivers helped or hurt gold since your reference, and how far gold has run ahead of or behind its drivers. The gap is context, not a signal: since 2011 it has not predicted the next one to three months (t ≈ 1.5).
3. Note the one- and three-month ranges. A move outside the 95% band suggests something new is happening, such as a war, a policy shift or a central-bank surprise.
4. Press **Save today as my baseline**. Next month, choose **My last saved entry** to compare against it. Entries stay in your browser; **Copy my log (CSV)** exports them.

Prices in Qatari riyals use the 3.64 peg and 31.1035 grams per troy ounce, before dealer premiums or making charges.

<p align="center">
<img src="assets/checkin.png" alt="Monthly check-in: inputs on the left; driver contributions, projection ranges and a fan chart on the right" width="100%">
</p>

---

## Method

### Data

| Series | Source | Transformation in the model |
|---|---|---|
| Gold, USD/oz, monthly average | World Bank Pink Sheet, via [datasets/gold-prices](https://github.com/datasets/gold-prices) | Log return, % |
| S&P 500, monthly | Robert Shiller, via [datasets/s-and-p-500](https://github.com/datasets/s-and-p-500) | Log return, % |
| Brent crude, monthly | US EIA, via [datasets/oil-prices](https://github.com/datasets/oil-prices) | Log return, % |
| US dollar index (DXY) | Rebuilt from Federal Reserve H.10 rates, via [datasets/exchange-rates](https://github.com/datasets/exchange-rates), with the ICE weights | Log return, % |
| 10-year TIPS real yield | FRED [DFII10](https://fred.stlouisfed.org/series/DFII10), monthly average | Change, percentage points |
| 10-year breakeven inflation | FRED [T10YIE](https://fred.stlouisfed.org/series/T10YIE), monthly average | Change, percentage points |
| VIX | FRED [VIXCLS](https://fred.stlouisfed.org/series/VIXCLS), monthly average | Log change, % |
| US CPI | BLS, via [datasets/cpi-us](https://github.com/datasets/cpi-us) | Deflator for the level model (October 2025, unpublished, is interpolated) |

### Driver model

```
gold return(t) = α + β1·Δreal yield(t) + β2·Δbreakeven(t) + β3·dollar return(t)
               + β4·S&P return(t) + β5·oil return(t) + β6·VIX change(t)
               + β7·gold return(t−1) + ε(t)
```

The model is estimated by OLS with Newey and West (1987) standard errors (three lags). It belongs to the same family as the World Gold Council's Gold Return Attribution Model (GRAM), a multiple regression of monthly gold returns. Driver importance uses the LMG method (Lindeman, Merenda and Gold, 1980): the Shapley-value split of R² across all 128 orderings of the seven drivers, which shares credit fairly among correlated drivers. Regimes are March 2006 to February 2022 and March 2022 onward. A Chow (1960) test at March 2022 and a scan of all break dates check the split.

### Level model and the structural bid

`log(real gold price) = a + b · real yield` is fitted on 2006 to 2021 and applied to every month; the gap between actual and implied price measures how far gold has moved beyond its old anchor. Level regressions on trending series can overstate fit, so this gap is used only descriptively.

### Attribution of recent months

Each month's return is split into the contribution of each driver group (coefficient × that month's driver move), plus an unexplained part that includes the constant. Since 2022 the constant has averaged +1.34% a month, which is the drift that central-bank buying is thought to have supplied. In 2026 that drift disappeared.

### Out-of-sample timing tests

From the 61st month onward, each model is re-estimated on data available at the time and used to predict gold over the following one and three months. The targets skip one month, because changes in monthly averages are mechanically correlated with the next month's change (Working, 1960). Skill is R² against the historical mean (Campbell and Thompson, 2008); hit rates are compared with assuming gold rises.

### Projection ranges

Centre: today's price, because no tested signal predicts the direction. Width: the gold volatility index divided by √12 if you enter it; otherwise the last 12 months' realised volatility, scaled from monthly averages to spot prices (× √1.5). Since 2008, plain ±1σ and ±1.96σ bands covered only 63% and 91% of next-month moves, so the multipliers are calibrated to 1.11σ and 2.44σ for one month and 1.37σ and 2.86σ for three months.

---

## Results tables

Full output, regenerated monthly: [reports/analysis_report.md](reports/analysis_report.md).

**Driver regressions (coefficient, Newey-West t-statistic in brackets, LMG share)**

| Driver | Before 2022 | LMG | Since March 2022 | LMG |
|---|---|---|---|---|
| Real 10-yr yield (pp) | −8.93 (−5.11) | 19.8% | −3.07 (−1.70) | 8.7% |
| Inflation expectations (pp) | 6.41 (2.97) | 4.1% | 17.02 (4.27) | 8.7% |
| US dollar index (%) | −0.70 (−3.45) | 12.8% | −1.22 (−4.99) | 19.4% |
| S&P 500 (%) | −0.31 (−2.94) | 2.6% | −0.14 (−0.62) | 1.6% |
| Brent oil (%) | 0.00 (0.12) | 0.8% | −0.02 (−0.55) | 0.8% |
| VIX (%) | 0.00 (0.10) | 0.9% | 0.01 (0.19) | 0.5% |
| Last month's gold move (%) | −0.01 (−0.08) | 0.6% | 0.32 (3.29) | 10.9% |
| Constant (% a month) | 0.73 (3.55) | | 1.34 (3.73) | |
| R², months | 41.5%, 192 | | 50.5%, 57 | |

**Out-of-sample skill (expanding window from 2011)**

| Predictor | 3-month R² | 1-month R² | 3-month hit rate | "Always up" hit rate |
|---|---|---|---|---|
| Real-yield level | +11.5% | +4.7% | 59.1% | 58.1% |
| Valuation gap vs real yields | +5.5% | +1.4% | 57.0% | 58.1% |
| Oil, this month | +1.2% | −2.0% | 57.0% | 58.1% |
| Dollar, this month | −0.5% | −0.9% | 58.1% | 58.1% |
| Last month's gold move | −1.0% | −1.2% | 58.1% | 58.1% |
| S&P 500, this month | −1.1% | −0.6% | 58.1% | 58.1% |
| All seven drivers | −1.2% | −6.5% | 56.5% | 58.1% |

The best score has the wrong sign for theory: high real yields were followed by gains, mostly in 2023 to 2025. That looks like an artefact of one regime, not a usable signal.

---

## Assumptions and limitations

The explorer has a full critique section; in brief:

- **Association, not causation.** Fed news moves the dollar, yields and gold together; the weights measure co-movement.
- **Weights drift.** The March 2022 break is significant, but a scan of all dates finds larger F statistics in mid-2009, so "one regime change" is a simplification.
- **Monthly averages** smooth turning points and add persistence; the momentum weight is partly an averaging effect, and spot ranges are scaled up to compensate.
- **Missing drivers.** Central-bank purchases, Chinese and Indian demand and geopolitical risk are not in the data; half of each month stays unexplained. The DXY is 58% euro, while most physical demand is in Asia.
- **Small post-2022 sample** (57 months): the dollar and breakeven weights are firm; the real-yield weight is not (t = −1.7).
- **Event study** of six wars is illustrative, not statistical.
- **Data:** the dollar index is rebuilt from Fed rates rather than the ICE quote; Shiller's latest S&P month is provisional.

---

## Reproduce or update

Requires Python 3.10 or later.

```bash
git clone https://github.com/khawar89/gold-price-drivers.git
cd gold-price-drivers
pip install -r requirements.txt
python scripts/update_data.py     # downloads every source, rebuilds data/ and injects it into index.html
python scripts/analysis.py        # writes reports/analysis_report.md
```

Then open `index.html` in a browser. The page is a single self-contained file with no build step.

**Automatic refresh.** The workflow in `.github/workflows/refresh.yml` runs at 06:17 UTC on the 5th of every month, after the World Bank publishes the previous month's gold average. It commits new data only when something changed, and GitHub Pages republishes the page. You can also run it by hand from the **Actions** tab (*Refresh data* → *Run workflow*). If any source fails, the script stops and changes nothing.

The narrative text about 2026 reflects December 2026. Figures, charts, weights, ranges and the latest-month labels update with the data.

---

## Repository structure

```
index.html                     the explorer (served by GitHub Pages); data embedded as JSON blocks
data/gold_monthly.csv          merged monthly dataset, 2006 onward
data/latest_daily.json         latest daily values used to prefill the check-in
data/model_outputs.json        out-of-sample table and war event windows
scripts/update_data.py         downloads sources, rebuilds data, injects it into index.html
scripts/analysis.py            regressions, LMG, break tests, timing tests, range calibration
reports/analysis_report.md     the statistical report produced by analysis.py
assets/                        screenshots and the social preview image
.github/workflows/refresh.yml   monthly automatic refresh
```

---

## Sources and references

**Data:** World Bank Commodity Price Data; Robert Shiller, *Irrational Exuberance* data; US Energy Information Administration; Federal Reserve Board H.10; US Bureau of Labor Statistics; Federal Reserve Bank of St. Louis (FRED); the latest gold quote for the check-in comes from Stooq or, failing that, Yahoo Finance (COMEX futures), else the latest monthly average.

**Research and market sources**

- World Gold Council, [Gold Return Attribution Model](https://www.gold.org/goldhub/tools/gold-return-attribution-model); [Gold Outlook 2027](https://www.gold.org/goldhub/research/gold-outlook-2027); [Gold Demand Trends, Full Year 2025: Central banks](https://gold.org/goldhub/research/gold-demand-trends/gold-demand-trends-full-year-2025/central-banks)
- RBC Wealth Management (2025), [Gold's regime change?](https://www.rbcwealthmanagement.com/en-us/insights/golds-regime-change)
- Janus Henderson Investors (2026), [What's behind the divergence between gold and real Treasury yields?](https://www.janushenderson.com/en-ie/investor/article/chart-to-watch-whats-behind-the-divergence-between-gold-and-real-treasury-yields/)
- WisdomTree (2026), [Gold and equities: why they are moving together](https://www.wisdomtree.com/us/insights/blog/gold-and-equities-why-they-are-moving-together-and-why-it-isn-t-unprecedented)
- Morningstar (2026), [Why is gold falling despite Iran war uncertainty?](https://www.morningstar.com/markets/why-is-gold-price-falling-despite-iran-war-uncertainty); Euronews (2026), [Gold vs oil during the Iran war](https://www.euronews.com/business/2026/05/08/gold-vs-oil-which-offers-better-protection-from-rising-prices-during-the-iran-war)
- Erb, C. B. and Harvey, C. R. (2013). The golden dilemma. *Financial Analysts Journal*, 69(4), 10–42. [NBER w18706](https://www.nber.org/papers/w18706)

**Methods**

- Andrews, D. W. K. (1993). Tests for parameter instability and structural change with unknown change point. *Econometrica*, 61(4), 821–856.
- Campbell, J. Y. and Thompson, S. B. (2008). Predicting excess stock returns out of sample. *Review of Financial Studies*, 21(4), 1509–1531.
- Chow, G. C. (1960). Tests of equality between sets of coefficients in two linear regressions. *Econometrica*, 28(3), 591–605.
- Lindeman, R. H., Merenda, P. F. and Gold, R. Z. (1980). *Introduction to Bivariate and Multivariate Analysis*. Scott, Foresman.
- Newey, W. K. and West, K. D. (1987). A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix. *Econometrica*, 55(3), 703–708.
- Working, H. (1960). Note on the correlation of first differences of averages in a random chain. *Econometrica*, 28(4), 916–918.

---

## Citation and licence

If you use this work, please cite it (see [CITATION.cff](CITATION.cff)):

> Naeem, K. (2026). *What moves the gold price? An interactive, transparent model of gold's drivers* (Version 1.0) [Computer software]. https://github.com/khawar89/gold-price-drivers

Code is released under the [MIT licence](LICENSE). Data remain subject to their providers' terms.

**Disclaimer.** This is an educational analysis. It is not investment advice, and past relationships between gold and its drivers may not hold in future.

*Built by Khawar Naeem, December 2026, with analysis support from Claude (Anthropic).*
