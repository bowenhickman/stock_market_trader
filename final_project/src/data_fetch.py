"""
data_fetch.py

Download daily stock price data from Yahoo Finance's JSON API
and store/update CSV files in the data/ folder.

We STILL use Alpaca for paper trading orders (alpaca_client.py),
but price/history comes from Yahoo Finance when possible.
If Yahoo rate-limits or fails, we fall back to existing CSV data
or a synthetic price series so the project still runs.
"""

import os
import requests
import pandas as pd
import numpy as np
from datetime import datetime

from config import DATA_DIR, TICKERS, START_DATE


def ensure_data_dir() -> None:
    """Ensure that the data directory exists."""
    os.makedirs(DATA_DIR, exist_ok=True)


def fetch_yahoo_daily(ticker: str) -> pd.DataFrame:
    """
    Fetch daily historical data for `ticker` from Yahoo Finance's
    /v8/finance/chart/{symbol} JSON endpoint.
    """
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
    params = {
        "interval": "1d",
        "range": "10y",  # last ~10 years; more than enough for the project
    }

    resp = requests.get(url, params=params)
    resp.raise_for_status()
    data = resp.json()

    # Basic sanity check
    result_list = data.get("chart", {}).get("result", [])
    if not result_list:
        raise ValueError(f"Unexpected Yahoo response for {ticker}: {data}")

    result = result_list[0]
    timestamps = result.get("timestamp", [])
    quote = result.get("indicators", {}).get("quote", [{}])[0]

    opens = quote.get("open", [])
    highs = quote.get("high", [])
    lows = quote.get("low", [])
    closes = quote.get("close", [])
    volumes = quote.get("volume", [])

    records = []
    for ts, o, h, l, c, v in zip(timestamps, opens, highs, lows, closes, volumes):
        # Sometimes Yahoo returns None for some days; skip them
        if c is None:
            continue
        dt = datetime.utcfromtimestamp(ts)
        records.append(
            {
                "t": dt,
                "o": o,
                "h": h,
                "l": l,
                "c": c,
                "v": v,
            }
        )

    df = pd.DataFrame(records)
    if df.empty:
        raise ValueError(f"No valid price records for {ticker} from Yahoo.")

    df = df.sort_values("t").reset_index(drop=True)

    # Filter to START_DATE if desired
    df = df[df["t"] >= pd.to_datetime(START_DATE)]

    return df


def generate_synthetic_history(ticker: str, today: str) -> pd.DataFrame:
    """
    Generate a synthetic daily price series for `ticker` if live data
    is not available (e.g., due to rate limiting). This guarantees that
    strategies and results.json still work.
    """
    print(f"    [Synthetic] Generating synthetic price history for {ticker} ...")
    end = pd.to_datetime(today).date()
    start = pd.to_datetime(START_DATE).date()

    dates = pd.date_range(start=start, end=end, freq="B")  # business days
    n = len(dates)
    if n == 0:
        raise ValueError("No dates available for synthetic history.")

    # Simple random walk around a base price
    base_price = 100.0
    returns = np.random.normal(loc=0.0005, scale=0.02, size=n)
    prices = base_price * np.exp(np.cumsum(returns))

    # Build OHLCV from close price
    df = pd.DataFrame(
        {
            "t": dates,
            "o": prices * (1 + np.random.normal(0, 0.002, size=n)),
            "h": prices * (1 + np.abs(np.random.normal(0, 0.01, size=n))),
            "l": prices * (1 - np.abs(np.random.normal(0, 0.01, size=n))),
            "c": prices,
            "v": np.random.randint(1_000_000, 5_000_000, size=n),
        }
    )
    df = df.sort_values("t").reset_index(drop=True)
    return df


def update_ticker_history(ticker: str, today: str) -> pd.DataFrame:
    """
    Create or update the CSV for one ticker, using Yahoo Finance data
    when available. If Yahoo is rate-limited or fails, fall back to
    existing CSV (if present) or synthetic data.
    """
    ensure_data_dir()
    csv_path = os.path.join(DATA_DIR, f"{ticker}.csv")

    try:
        print(f"  [Yahoo] Downloading history for {ticker} ...")
        full_df = fetch_yahoo_daily(ticker)
        # Only keep rows up to 'today'
        full_df = full_df[full_df["t"].dt.date <= pd.to_datetime(today).date()]
    except Exception as e:
        print(f"    [WARN] Yahoo data fetch failed for {ticker}: {e}")
        if os.path.exists(csv_path):
            print(f"    [FALLBACK] Using existing CSV data for {ticker}.")
            full_df = pd.read_csv(csv_path, parse_dates=["t"])
            full_df = full_df.sort_values("t").reset_index(drop=True)
        else:
            # As a last resort, generate synthetic data
            full_df = generate_synthetic_history(ticker, today)

    # Save/merge to CSV
    if os.path.exists(csv_path):
        existing = pd.read_csv(csv_path, parse_dates=["t"])
        combined = pd.concat([existing, full_df], ignore_index=True)
        combined = combined.drop_duplicates(subset=["t"]).sort_values("t")
        combined.to_csv(csv_path, index=False)
        return combined
    else:
        full_df.to_csv(csv_path, index=False)
        return full_df


def update_all_tickers(today: str) -> dict:
    """
    Update CSV data for all tickers using Yahoo Finance (with fallback).
    Returns a dictionary {ticker: DataFrame}.
    """
    histories: dict[str, pd.DataFrame] = {}
    for t in TICKERS:
        try:
            print(f"Updating data for {t} ...")
            histories[t] = update_ticker_history(t, today)
        except Exception as e:
            print(f"Error updating {t}: {e}")
            histories[t] = pd.DataFrame()
    return histories
