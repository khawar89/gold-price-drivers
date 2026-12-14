"""Refresh the data behind the gold explorer and inject it into index.html.

Usage:  python scripts/update_data.py

Sources (all public, no API key needed):
  - Gold, monthly average (World Bank Pink Sheet) via github.com/datasets/gold-prices
  - S&P 500, monthly (Robert Shiller) via github.com/datasets/s-and-p-500
  - Brent crude, monthly (US EIA) via github.com/datasets/oil-prices
  - Exchange rates, monthly (Federal Reserve H.10) via github.com/datasets/exchange-rates
  - US CPI via github.com/datasets/cpi-us
  - FRED: DFII10 (10-yr TIPS real yield), T10YIE (10-yr breakeven), VIXCLS, GVZCLS,
    DCOILBRENTEU, SP500 and DEX* exchange rates (daily closes for the check-in defaults)

If any download fails, the script stops and leaves every file unchanged.
Set GOLD_CACHE=<folder> to read pre-downloaded copies instead (used for offline tests).
"""
import io, json, os, re, sys, datetime as dt
from pathlib import Path
import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
GH = "https://raw.githubusercontent.com/datasets"
FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv"
START = "2006-01-01"
CACHE = os.environ.get("GOLD_CACHE")
DXY_W = {"Euro": -0.576, "Japan": 0.136, "United Kingdom": -0.119, "Canada": 0.091, "Sweden": 0.042, "Switzerland": 0.036}


def get(url, name):
    if CACHE and (Path(CACHE) / name).exists():
        return (Path(CACHE) / name).read_text()
    r = requests.get(url, timeout=90, headers={"User-Agent": "gold-price-drivers/1.0 (github.com/khawar89/gold-price-drivers)"})
    r.raise_for_status()
    return r.text


def fred(series, monthly=True, start=START):
    url = f"{FRED}?id={series}&cosd={start}" + ("&fq=Monthly&fam=avg" if monthly else "")
    df = pd.read_csv(io.StringIO(get(url, f"fred_{series}_{'m' if monthly else 'd'}.csv")))
    df.columns = ["date", "v"]
    df["date"] = pd.to_datetime(df["date"])
    df["v"] = pd.to_numeric(df["v"], errors="coerce")
    return df.dropna().set_index("date")["v"]


def month_index(s):
    s.index = pd.to_datetime(s.index).to_period("M").to_timestamp()
    return s.groupby(level=0).mean()


def load_long():
    g = pd.read_csv(io.StringIO(get(f"{GH}/gold-prices/main/data/monthly.csv", "gh_gold.csv")))
    gold = month_index(pd.Series(g["Price"].values, index=pd.to_datetime(g["Date"] + "-01")))
    s = pd.read_csv(io.StringIO(get(f"{GH}/s-and-p-500/main/data/data.csv", "gh_spx.csv")), parse_dates=["Date"])
    spx = month_index(s.set_index("Date")["SP500"])
    b = pd.read_csv(io.StringIO(get(f"{GH}/oil-prices/main/data/brent-monthly.csv", "gh_brent.csv")))
    brent = month_index(pd.Series(b.iloc[:, 1].values, index=pd.to_datetime(b.iloc[:, 0])))
    c = pd.read_csv(io.StringIO(get(f"{GH}/cpi-us/main/data/cpiai.csv", "gh_cpi.csv")), parse_dates=["Date"])
    cpi = month_index(c.set_index("Date").iloc[:, 0])
    fx = pd.read_csv(io.StringIO(get(f"{GH}/exchange-rates/main/data/monthly.csv", "gh_fx.csv")), parse_dates=["Date"])
    fx = fx.pivot_table(index="Date", columns="Country", values="Exchange rate")
    # file gives local units per USD; DXY formula wants EURUSD, USDJPY, GBPUSD, USDCAD, USDSEK, USDCHF
    q = {"Euro": 1 / fx["Euro"], "Japan": fx["Japan"], "United Kingdom": 1 / fx["United Kingdom"],
         "Canada": fx["Canada"], "Sweden": fx["Sweden"], "Switzerland": fx["Switzerland"]}
    dxy = 50.14348112 * np.prod([q[k] ** w for k, w in DXY_W.items()], axis=0)
    dxy = month_index(pd.Series(dxy, index=fx.index))
    return gold, spx, brent, cpi, dxy


def build_monthly(gold, spx, brent, cpi, dxy):
    real, be, vix = (month_index(fred(x)) for x in ("DFII10", "T10YIE", "VIXCLS"))
    df = pd.concat({"gold": gold, "spx": spx, "dxy": dxy, "brent": brent, "real10": real, "be10": be, "vix": vix, "cpi": cpi}, axis=1)
    df = df[df.index >= START]
    core = ["gold", "spx", "dxy", "brent", "real10", "be10", "vix"]
    last = df[core].dropna().index.max()
    df = df.loc[:last]
    # CPI can lag or have gaps (October 2025 was not published): log-interpolate, then carry forward
    df["cpi"] = np.exp(np.log(df["cpi"]).interpolate(limit_area="inside")).ffill()
    df[core] = df[core].interpolate(limit_area="inside", limit=1)
    if df[core + ["cpi"]].isna().any().any():
        raise ValueError("Gaps remain in the monthly data:\n" + str(df[df.isna().any(axis=1)]))
    return df


EVENTS = [("Gulf War", "Iraq invades Kuwait, Aug 1990", "1990-07"), ("Iraq War", "US-led invasion, Mar 2003", "2003-02"),
          ("Russia–Ukraine", "Invasion, 24 Feb 2022", "2022-02"), ("Israel–Hamas", "7 Oct 2023 attack", "2023-09"),
          ("Israel–Iran", "12-day war, Jun 2025", "2025-05"), ("US–Iran", "War from late Feb 2026", "2026-02")]


def event_windows(gold, brent, spx):
    out = []
    for name, sub, base in EVENTS:
        t0 = pd.Timestamp(base + "-01")
        rng = pd.date_range(t0 - pd.DateOffset(months=3), t0 + pd.DateOffset(months=6), freq="MS")
        row = {"name": name, "sub": sub, "base": base}
        for k, s in (("gold", gold), ("oil", brent), ("spx", spx)):
            v = s.reindex(rng)
            row[k] = [None if pd.isna(x) else round(100 * x / s[t0], 1) for x in v]
        out.append(row)
    return out


def returns(df):
    X = pd.DataFrame(index=df.index)
    X["gold"] = 100 * np.log(df.gold).diff()
    X["d_real"] = df.real10.diff()
    X["d_be"] = df.be10.diff()
    for k, c in (("dxy", "dxy"), ("spx", "spx"), ("oil", "brent"), ("vix", "vix")):
        X[k] = 100 * np.log(df[c]).diff()
    X["mom"] = X["gold"].shift(1)
    return X


DRIVERS = ["d_real", "d_be", "dxy", "spx", "oil", "vix", "mom"]


def lstsq_pred(Xtr, ytr, xnew):
    A = np.column_stack([np.ones(len(Xtr)), Xtr])
    b = np.linalg.lstsq(A, ytr, rcond=None)[0]
    return b[0] + xnew @ b[1:]


def oos_table(df, start=60):
    """Expanding-window, out-of-sample tests. Targets skip one month so that
    averaging cannot create a false signal: tgt1 = return in month t+2,
    tgt3 = log change from month t+1 to month t+4."""
    X = returns(df)
    lg = 100 * np.log(df.gold)
    X["tgt1"] = X["gold"].shift(-2)
    X["tgt3"] = lg.shift(-4) - lg.shift(-1)
    X["real_lvl"] = df.real10
    greal = df.gold / df.cpi
    X = X.iloc[1:]
    specs = {"All seven drivers": DRIVERS, "Last month's gold move": ["gold"], "Real-yield level": ["real_lvl"],
             "Dollar, this month": ["dxy"], "S&P 500, this month": ["spx"], "Oil, this month": ["oil"], "Valuation gap vs real yields": "prem"}
    res = []
    for name, feats in specs.items():
        row = [name]
        for tgt, lag in (("tgt3", 4), ("tgt1", 2)):
            pm, pz, y = [], [], []
            for i in range(start, len(X)):
                if pd.isna(X[tgt].iloc[i]):
                    continue
                n_tr = i - lag + 1  # rows whose target was known at time i
                if feats == "prem":
                    sub = X.iloc[: i + 1]
                    A = np.column_stack([np.ones(i + 1), sub.real_lvl])
                    b = np.linalg.lstsq(A, np.log(greal.loc[sub.index]), rcond=None)[0]
                    prem = np.log(greal.loc[sub.index]).values - A @ b
                    F = prem.reshape(-1, 1)
                else:
                    F = X[feats].iloc[: i + 1].values
                tr = slice(0, n_tr)
                ytr = X[tgt].iloc[tr].values
                ok = ~np.isnan(ytr) & ~np.isnan(F[tr]).any(axis=1)
                if ok.sum() < 30 or np.isnan(F[i]).any():
                    continue
                pm.append(lstsq_pred(F[tr][ok], ytr[ok], F[i]))
                pz.append(ytr[ok].mean())
                y.append(X[tgt].iloc[i])
            pm, pz, y = map(np.array, (pm, pz, y))
            r2 = 1 - ((y - pm) ** 2).sum() / ((y - pz) ** 2).sum()
            row.append(round(100 * r2, 1))
            if tgt == "tgt3":
                hit = 100 * (np.sign(pm) == np.sign(y)).mean()
                base = 100 * (np.sign(pz) == np.sign(y)).mean()
        row += [round(hit, 1), round(base, 1)]
        res.append(row)
    res.sort(key=lambda r: -r[1])
    return res


def latest_daily(df):
    start = (dt.date.today() - dt.timedelta(days=60)).isoformat()
    last = {}
    for k, s in {"real": "DFII10", "be": "T10YIE", "vix": "VIXCLS", "gvz": "GVZCLS", "oil": "DCOILBRENTEU", "spx": "SP500"}.items():
        x = fred(s, monthly=False, start=start)
        last[k] = (round(float(x.iloc[-1]), 2), x.index[-1].date())
    fx = {}
    for k, s, inv in (("Euro", "DEXUSEU", False), ("Japan", "DEXJPUS", False), ("United Kingdom", "DEXUSUK", False),
                      ("Canada", "DEXCAUS", False), ("Sweden", "DEXSDUS", False), ("Switzerland", "DEXSZUS", False)):
        fx[k] = fred(s, monthly=False, start=start)
    common = pd.concat(fx, axis=1).dropna()
    r = common.iloc[-1]
    dxy = 50.14348112 * np.prod([r[k] ** w for k, w in DXY_W.items()])
    last["dxy"] = (round(float(dxy), 2), common.index[-1].date())
    gold_note = None
    try:  # 1) latest gold spot from Stooq
        q = pd.read_csv(io.StringIO(get("https://stooq.com/q/l/?s=xauusd&f=sd2t2c&h&e=csv", "stooq_xauusd.csv")))
        gv, gd = float(q["Close"].iloc[0]), pd.to_datetime(q["Date"].iloc[0]).date()
        last["gold"] = (round(gv, 1), gd)
        gold_note = f"the Stooq spot quote of {gd:%-d %B %Y}"
    except Exception as e:
        print(f"Stooq gold quote unavailable ({e}); trying Yahoo Finance.")
    if gold_note is None:
        try:  # 2) COMEX gold futures (GC=F) from Yahoo Finance, close to spot
            j = json.loads(get("https://query1.finance.yahoo.com/v8/finance/chart/GC=F?range=5d&interval=1d", "yahoo_gcf.json"))
            meta = j["chart"]["result"][0]["meta"]
            gv, gd = float(meta["regularMarketPrice"]), dt.datetime.fromtimestamp(meta["regularMarketTime"], dt.timezone.utc).date()
            last["gold"] = (round(gv, 1), gd)
            gold_note = f"the COMEX gold futures price (Yahoo Finance) of {gd:%-d %B %Y}, which runs slightly above spot"
        except Exception as e:
            print(f"Yahoo gold quote unavailable ({e}); using the latest monthly average.")
    if gold_note is None:  # 3) fall back to the latest monthly average, clearly labelled
        last["gold"] = (round(float(df.gold.iloc[-1]), 1), df.index[-1].date())
        gold_note = f"the {df.index[-1]:%B %Y} monthly average (replace it with today's spot price)"
    f = lambda d: f"{d:%-d %b}"
    note = (f"Prefilled today values: gold is {gold_note}; real yield ({f(last['real'][1])}), breakeven ({f(last['be'][1])}), "
            f"VIX ({f(last['vix'][1])}), GVZ ({f(last['gvz'][1])}) and S&P 500 ({f(last['spx'][1])}) are FRED closes; "
            f"Brent is the FRED close of {f(last['oil'][1])}; the dollar index is rebuilt from Fed exchange rates of {f(last['dxy'][1])}.")
    newest = max(v[1] for v in last.values())
    return {"asof": f"{newest:%-d %B %Y}", "note": note, "v": {k: v[0] for k, v in last.items()}}


def inject(html, blocks):
    for bid, obj in blocks.items():
        payload = json.dumps(obj, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
        pat = re.compile(rf'(<script type="application/json" id="{bid}">)(.*?)(</script>)', re.S)
        if not pat.search(html):
            raise ValueError(f"Block {bid} not found in index.html")
        html = pat.sub(lambda m: m.group(1) + payload + m.group(3), html, count=1)
    return html


def main():
    gold, spx, brent, cpi, dxy = load_long()
    df = build_monthly(gold, spx, brent, cpi, dxy)
    events = event_windows(gold, brent, spx)
    oos = oos_table(df)
    today = latest_daily(df)
    cols = ["gold", "spx", "dxy", "brent", "real10", "be10", "vix", "cpi"]
    main_block = {"start": df.index[0].strftime("%Y-%m"), "cols": cols,
                  "rows": [[None if pd.isna(x) else round(float(x), 3) for x in r] for r in df[cols].values]}
    html_path = ROOT / "index.html"
    html = inject(html_path.read_text(), {"d-main": main_block, "d-events": events, "d-oos": oos, "d-today": today})
    # all good: write outputs
    html_path.write_text(html)
    (ROOT / "data").mkdir(exist_ok=True)
    df.round(4).to_csv(ROOT / "data" / "gold_monthly.csv", index_label="month")
    (ROOT / "data" / "latest_daily.json").write_text(json.dumps(today, indent=2, ensure_ascii=False))
    (ROOT / "data" / "model_outputs.json").write_text(json.dumps({"oos": oos, "events": events}, indent=1, ensure_ascii=False))
    print(f"Updated through {df.index[-1]:%B %Y} ({len(df)} months); defaults as of {today['asof']}.")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Refresh failed, nothing was changed: {e}", file=sys.stderr)
        sys.exit(1)
