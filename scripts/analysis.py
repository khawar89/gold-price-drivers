"""Statistical report behind the gold explorer.

Usage:  python scripts/analysis.py      (reads data/gold_monthly.csv, writes reports/analysis_report.md)

Contents: driver regressions by regime with Newey-West t-statistics, LMG (Shapley)
importance, a Chow test at March 2022 and a scan of all break dates, the
yearly gap against pre-2022 drivers, the out-of-sample timing table, the test
of whether the gap predicts future returns, and the calibration of volatility ranges.
"""
import itertools, json
from math import factorial
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
DRIVERS = ["d_real", "d_be", "dxy", "spx", "oil", "vix", "mom"]
NAMES = {"d_real": "Real 10-yr yield (pp)", "d_be": "Inflation expectations (pp)", "dxy": "US dollar index (%)", "spx": "S&P 500 (%)",
         "oil": "Brent oil (%)", "vix": "VIX (%)", "mom": "Last month's gold move (%)"}


def returns(df):
    X = pd.DataFrame(index=df.index)
    X["gold"] = 100 * np.log(df.gold).diff()
    X["d_real"] = df.real10.diff()
    X["d_be"] = df.be10.diff()
    for k, c in (("dxy", "dxy"), ("spx", "spx"), ("oil", "brent"), ("vix", "vix")):
        X[k] = 100 * np.log(df[c]).diff()
    X["mom"] = X["gold"].shift(1)
    return X.dropna()


def fit(d):
    return sm.OLS(d["gold"], sm.add_constant(d[DRIVERS])).fit(cov_type="HAC", cov_kwds={"maxlags": 3})


def lmg(d):
    r2 = {frozenset(): 0.0}
    for k in range(1, len(DRIVERS) + 1):
        for S in itertools.combinations(DRIVERS, k):
            r2[frozenset(S)] = sm.OLS(d["gold"], sm.add_constant(d[list(S)])).fit().rsquared
    n, out = len(DRIVERS), {}
    for c in DRIVERS:
        others = [x for x in DRIVERS if x != c]
        out[c] = sum(factorial(k) * factorial(n - k - 1) / factorial(n) * (r2[frozenset(S) | {c}] - r2[frozenset(S)])
                     for k in range(n) for S in itertools.combinations(others, k))
    return out


def main():
    df = pd.read_csv(ROOT / "data" / "gold_monthly.csv", index_col=0, parse_dates=True)
    X = returns(df)
    end = X.index[-1].strftime("%Y-%m")
    periods = {"Before 2022": ("2006-03", "2022-02"), "Since March 2022": ("2022-03", end),
               "Last 10 years": (X.index[-120].strftime("%Y-%m"), end)}
    L = [f"# Gold price drivers: statistical report\n\nData: {X.index[0]:%B %Y} to {X.index[-1]:%B %Y}, monthly. "
         "Dependent variable: gold's monthly log return (%). OLS with Newey-West (3 lags) t-statistics.\n"]
    L.append("## 1. Regressions and driver weights\n")
    hdr = "| Driver | " + " | ".join(f"{p}: coef (t) | LMG" for p in periods) + " |"
    L += [hdr, "|" + "---|" * (1 + 2 * len(periods))]
    fits = {p: (fit(X.loc[a:b]), lmg(X.loc[a:b]), len(X.loc[a:b])) for p, (a, b) in periods.items()}
    for c in DRIVERS:
        L.append(f"| {NAMES[c]} | " + " | ".join(f"{m.params[c]:.3f} ({m.tvalues[c]:.2f}) | {100*w[c]:.1f}%" for m, w, _ in fits.values()) + " |")
    L.append("| Constant | " + " | ".join(f"{m.params['const']:.3f} ({m.tvalues['const']:.2f}) | " for m, _, _ in fits.values()) + " |")
    L.append("| R², n | " + " | ".join(f"{100*m.rsquared:.1f}% | n = {n}" for m, _, n in fits.values()) + " |\n")
    L.append("LMG splits each period's R² among the drivers, so the LMG column sums to R².\n")

    L.append("## 2. Is there a regime break?\n")
    d = X.loc["2006-03":end]
    ssr = lambda D: sm.OLS(D["gold"], sm.add_constant(D[DRIVERS])).fit().ssr
    k, n, Sp = len(DRIVERS) + 1, len(d), ssr(d)
    S1, S2 = ssr(d.loc[:"2022-02"]), ssr(d.loc["2022-03":])
    F = ((Sp - S1 - S2) / k) / ((S1 + S2) / (n - 2 * k))
    L.append(f"Chow test at March 2022: F = {F:.2f}, p = {1 - stats.f.cdf(F, k, n - 2 * k):.4f}.\n")
    scan = []
    for b in pd.date_range(d.index[30], d.index[-30], freq="MS"):
        a1, a2 = d.loc[: b - pd.DateOffset(months=1)], d.loc[b:]
        scan.append((((Sp - ssr(a1) - ssr(a2)) / k) / ((ssr(a1) + ssr(a2)) / (n - 2 * k)), b))
    scan.sort(reverse=True)
    L.append("Strongest break dates in a scan of all candidates (F): " + ", ".join(f"{b:%b %Y} ({f:.2f})" for f, b in scan[:5]) +
             ". The F values are descriptive; a sup-F scan needs Andrews critical values, not the standard F table.\n")

    L.append("## 3. Yearly gap against the pre-2022 drivers (log points)\n")
    mpre = fits["Before 2022"][0]
    gap = (X["gold"] - sm.add_constant(X[DRIVERS]) @ mpre.params).groupby(X.index.year).sum()
    L += ["| Year | Actual | Gap |", "|---|---|---|"] + [f"| {y} | {X['gold'].groupby(X.index.year).sum()[y]:.1f} | {g:+.1f} |" for y, g in gap.loc[2016:].items()] + [""]

    L.append("## 4. Out-of-sample timing tests\n")
    oos = json.loads((ROOT / "data" / "model_outputs.json").read_text())["oos"]
    L += ["Expanding window from the 61st month; targets skip one month to remove the averaging artefact. "
          "R² is measured against the historical mean return.\n", "| Predictor | 3-month R² | 1-month R² | 3-month hit rate | 'Always up' hit rate |", "|---|---|---|---|---|"]
    L += [f"| {r[0]} | {r[1]:+.1f}% | {r[2]:+.1f}% | {r[3]:.1f}% | {r[4]:.1f}% |" for r in oos] + [""]
    Y = pd.DataFrame({"lvl": df.real10, "t3": (100 * np.log(df.gold)).shift(-4) - (100 * np.log(df.gold)).shift(-1)}).dropna()
    m = sm.OLS(Y.t3, sm.add_constant(Y.lvl)).fit(cov_type="HAC", cov_kwds={"maxlags": 6})
    L.append(f"Real-yield level coefficient on the next 3-month return (full sample): {m.params['lvl']:+.2f} (t = {m.tvalues['lvl']:.2f}). "
             "The sign is the opposite of theory: high real yields were followed by gains, mostly in 2023 to 2025.\n")

    res = pd.Series(index=X.index, dtype=float)
    for i in range(60, len(X)):
        res.iloc[i] = sm.OLS(X["gold"].iloc[: i + 1], sm.add_constant(X[DRIVERS].iloc[: i + 1])).fit().resid.iloc[-1]
    G = pd.DataFrame({"gap": res, "f1": X["gold"].shift(-2), "f3": X["gold"].shift(-2) + X["gold"].shift(-3) + X["gold"].shift(-4)}).dropna()
    for f in ("f1", "f3"):
        g = sm.OLS(G[f], sm.add_constant(G["gap"])).fit(cov_type="HAC", cov_kwds={"maxlags": 4})
        L.append(f"Does this month's gap against the drivers predict the {'next month' if f=='f1' else 'next three months'}? "
                 f"coef {g.params['gap']:+.3f}, t = {g.tvalues['gap']:.2f}, R² = {100*g.rsquared:.1f}%.\n")

    L.append("## 5. Are the projection ranges calibrated?\n")
    r = X["gold"]
    sd = r.rolling(12).std().shift(1)
    z = (r / sd).dropna().loc["2008":].abs()
    z3 = ((r.rolling(3).sum().shift(-2)) / (sd * np.sqrt(3))).dropna().loc["2008":].abs()
    L.append(f"With trailing 12-month volatility, plain ±1σ and ±1.96σ bands covered {100*(z<1).mean():.0f}% and {100*(z<1.96).mean():.0f}% of next-month moves "
             f"(targets 68% and 95%). Calibrated multipliers: 1 month {np.quantile(z,.68):.2f}σ and {np.quantile(z,.95):.2f}σ; "
             f"3 months {np.quantile(z3,.68):.2f}σ and {np.quantile(z3,.95):.2f}σ (σ scaled by √3).\n")
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports" / "analysis_report.md").write_text("\n".join(L))
    print("Wrote reports/analysis_report.md")


if __name__ == "__main__":
    main()
