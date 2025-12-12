"""
strategies.py

Implements three trading strategies and a backtester with short selling:
- Mean reversion
- Simple moving average crossover
- Breakout (new N-day high/low)
"""

import numpy as np
import pandas as pd
from config import (
    MEAN_REV_WINDOW, MEAN_REV_Z_ENTRY, MEAN_REV_Z_EXIT,
    SMA_FAST, SMA_SLOW,
    BREAKOUT_LOOKBACK,
)


def prepare_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add indicators needed by the strategies to a price DataFrame.
    The input df must have column 'c' for closing price and 't' for date.
    """
    df = df.copy()
    df["close"] = df["c"]

    # Mean reversion indicators
    df["mr_mean"] = df["close"].rolling(MEAN_REV_WINDOW).mean()
    df["mr_std"] = df["close"].rolling(MEAN_REV_WINDOW).std(ddof=0)
    df["mr_z"] = (df["close"] - df["mr_mean"]) / df["mr_std"]

    # Moving averages
    df["sma_fast"] = df["close"].rolling(SMA_FAST).mean()
    df["sma_slow"] = df["close"].rolling(SMA_SLOW).mean()

    # Breakout bands
    df["hh_N"] = df["close"].rolling(BREAKOUT_LOOKBACK).max()
    df["ll_N"] = df["close"].rolling(BREAKOUT_LOOKBACK).min()

    return df


def trading_signal(df: pd.DataFrame, i: int, strategy_name: str) -> int:
    """
    Compute the trading signal at row i for the given strategy.
    Returns:
      +1  -> buy
      -1  -> sell (or short)
       0  -> hold
    """
    if strategy_name == "mean_reversion":
        z = df.loc[i, "mr_z"]
        if z <= -MEAN_REV_Z_ENTRY:
            return 1
        elif z >= MEAN_REV_Z_ENTRY:
            return -1
        else:
            return 0

    elif strategy_name == "sma_crossover":
        fast = df.loc[i, "sma_fast"]
        slow = df.loc[i, "sma_slow"]
        if fast > slow:
            return 1
        elif fast < slow:
            return -1
        else:
            return 0

    elif strategy_name == "breakout":
        close = df.loc[i, "close"]
        hh = df.loc[i, "hh_N"]
        ll = df.loc[i, "ll_N"]
        if close >= hh:
            return 1
        elif close <= ll:
            return -1
        else:
            return 0

    return 0


def backtest_with_short(df: pd.DataFrame, strategy_name: str) -> dict:
    """
    Backtest one strategy on one ticker, allowing short selling.

    Logic:
      - If we are FLAT and get BUY -> open LONG at buy_price.
      - If we are FLAT and get SELL -> open SHORT at sell_price.
      - If we are LONG and get SELL -> close long, profit += sell - buy.
      - If we are SHORT and get BUY -> close short, profit += sell - buy.
    """
    df = prepare_indicators(df)
    df = df.dropna().reset_index(drop=True)

    profit = 0.0
    position = "flat"  # 'flat', 'long', or 'short'
    buy_price = None
    sell_price = None

    equity_curve = []

    for i in range(len(df)):
        price = df.loc[i, "close"]
        signal = trading_signal(df, i, strategy_name)

        # SELL signal
        if signal == -1:
            sell_price = price
            if position == "long" and buy_price is not None:
                # Close long: buy then sell
                profit += sell_price - buy_price
                position = "flat"
                buy_price = None
                sell_price = None
            elif position == "flat":
                # Open a new short position (sell first)
                position = "short"

        # BUY signal
        elif signal == 1:
            buy_price = price
            if position == "short" and sell_price is not None:
                # Close short: sell then buy
                profit += sell_price - buy_price
                position = "flat"
                sell_price = None
                buy_price = None
            elif position == "flat":
                # Open a new long position
                position = "long"

        equity_curve.append(profit)

    # Liquidate any open position at the last price
    last_price = df.loc[len(df) - 1, "close"]
    if position == "long" and buy_price is not None:
        profit += last_price - buy_price
    elif position == "short" and sell_price is not None:
        profit += sell_price - last_price

    equity_series = pd.Series(equity_curve)
    daily_returns = equity_series.diff().fillna(0)
    if daily_returns.std() > 0:
        sharpe = float(np.sqrt(252) * daily_returns.mean() / daily_returns.std())
    else:
        sharpe = 0.0

    if len(equity_series) > 0:
        running_max = equity_series.cummax()
        drawdown = equity_series - running_max
        max_drawdown = float(drawdown.min())
    else:
        max_drawdown = 0.0

    last_signal = trading_signal(df, len(df) - 1, strategy_name)

    return {
        "strategy": strategy_name,
        "total_profit": float(profit),
        "sharpe": sharpe,
        "max_drawdown": max_drawdown,
        "last_signal": int(last_signal),
    }


def analyze_all_strategies(df: pd.DataFrame) -> list[dict]:
    """
    Run all strategies on the DataFrame and return a list of result dicts.
    """
    strategies = ["mean_reversion", "sma_crossover", "breakout"]
    results: list[dict] = []
    for name in strategies:
        res = backtest_with_short(df, name)
        results.append(res)
    return results
