"""Measure how closely the AI stack moves together. Free: price data only, no Claude call.

For every company in the `ai_stack` chain of supply_chains.yaml it computes:
  - corr_nvda: correlation of daily returns with NVIDIA over the past year (1 = moves in lockstep)
  - corr_spy:  the same against the S&P 500, for comparison
  - deepseek:  % move on the "DeepSeek day" (close 24 Jan 2025 -> first close on/after 27 Jan 2025)
Writes ai_comove.json, which build_dashboard.py shows on the AI-stack lineage page.
Non-US shares trade while New York is closed, so for them the NVIDIA/SPY correlation also
tries a one-day lag and keeps the higher figure.

Run:  .venv/bin/python comove.py
"""
import json
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import yaml
import yfinance as yf

ROOT = Path(__file__).parent
CHAIN_ID = "ai_stack"
DS_BEFORE, DS_DAY = pd.Timestamp("2025-01-24"), pd.Timestamp("2025-01-27")


def closes(tickers, start, end):
    df = yf.download(tickers, start=start, end=end, auto_adjust=True, progress=False)["Close"]
    return df if isinstance(df, pd.DataFrame) else df.to_frame(tickers[0])


def main():
    chain = next(c for c in yaml.safe_load((ROOT / "supply_chains.yaml").read_text())["chains"] if c["id"] == CHAIN_ID)
    tickers = sorted({str(co["t"]) for st in chain["stages"] for g in st["groups"] for co in g["companies"]})
    allt = sorted(set(tickers) | {"NVDA", "SPY"})

    today = date.today()
    px = closes(allt, (today - timedelta(days=372)).isoformat(), today.isoformat())
    ret = px.pct_change(fill_method=None)
    ds = closes(allt, "2025-01-20", "2025-02-05")

    out = {}
    for t in tickers:
        r = ret[t].dropna()
        if len(r) < 60:
            out[t] = None
            continue
        us = "." not in t
        def corr(b):
            same = r.corr(ret[b].reindex(r.index))
            if us:
                return same
            lag = r.corr(ret[b].shift(1).reindex(r.index))
            return max(same, lag)
        s = ds[t].dropna()
        before, after = s[s.index <= DS_BEFORE], s[s.index >= DS_DAY]
        dsm = round((after.iloc[0] / before.iloc[-1] - 1) * 100, 1) if len(before) and len(after) else None
        out[t] = {"corr_nvda": round(float(corr("NVDA")), 2), "corr_spy": round(float(corr("SPY")), 2), "deepseek": dsm}

    s = ds["SPY"].dropna()
    spy_ds = round((s[s.index >= DS_DAY].iloc[0] / s[s.index <= DS_BEFORE].iloc[-1] - 1) * 100, 1)
    result = {"as_of": today.isoformat(), "period": "past 12 months, daily returns",
              "deepseek_spy": spy_ds, "tickers": out}
    (ROOT / "ai_comove.json").write_text(json.dumps(result, indent=1) + "\n")
    missing = [t for t, v in out.items() if v is None]
    print(f"Wrote ai_comove.json: {len(out) - len(missing)} tickers measured; no data for: {missing or 'none'}")


if __name__ == "__main__":
    main()
