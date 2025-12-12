"""
final_project.py

Main script for the DATA 5500 Stock Market Trading final project.

Steps:
1) Update CSV price histories via Alpaca's JSON API.
2) Run 3 strategies per ticker with short selling.
3) Store results in results.json (including best stock/strategy).
4) If the last day has a BUY/SELL signal, print a message and
   submit a paper order via Alpaca.
"""

import json
from pathlib import Path

from config import TODAY
from data_fetch import update_all_tickers
from strategies import analyze_all_strategies, prepare_indicators, trading_signal
from alpaca_client import submit_order

RESULTS_PATH = Path("results.json")


def main() -> None:
    print("=== FINAL PROJECT: Stock Market Trading ===")
    print(f"Run date: {TODAY}")
    print("Step 1: Updating data from Alpaca JSON API...")

    # 1) Get latest data and update CSV files
    histories = update_all_tickers(TODAY)

    all_results: list[dict] = []
    best_overall: dict | None = None

    # 2) Run strategies on each ticker
    print("Step 2: Running strategies on each ticker...")
    for ticker, df in histories.items():
        if df is None or df.empty:
            print(f"  [SKIP] No data for {ticker}.")
            continue

        print(f"  [RUN] Strategies for {ticker}...")
        ticker_results = analyze_all_strategies(df)

        for r in ticker_results:
            r["ticker"] = ticker
            all_results.append(r)
            if (best_overall is None) or (r["total_profit"] > best_overall["total_profit"]):
                best_overall = r

        # 3) For each strategy, check last-day signal and submit paper orders
        df_ind = prepare_indicators(df).dropna().reset_index(drop=True)
        last_idx = len(df_ind) - 1

        for strat_name in ["mean_reversion", "sma_crossover", "breakout"]:
            sig = trading_signal(df_ind, last_idx, strat_name)
            if sig == 1:
                msg = f"[{TODAY}] You should BUY {ticker} today using {strat_name}."
                print("  SIGNAL:", msg)
                submit_order(symbol=ticker, qty=1, side="buy")
            elif sig == -1:
                msg = f"[{TODAY}] You should SELL {ticker} today using {strat_name}."
                print("  SIGNAL:", msg)
                submit_order(symbol=ticker, qty=1, side="sell")
            else:
                # No trade for this strategy/ticker on last day
                pass

    # 4) Save all results to results.json
    print("Step 3: Writing results.json ...")
    output = {
        "date": TODAY,
        "results": all_results,
        "best_overall": best_overall,
    }

    with open(RESULTS_PATH, "w") as f:
        json.dump(output, f, indent=2)

    print(f"Step 4: Done. Results written to {RESULTS_PATH}")
    if best_overall:
        print(
            f"Best stock/strategy: {best_overall['ticker']} / "
            f"{best_overall['strategy']} with profit {best_overall['total_profit']:.2f}"
        )


if __name__ == "__main__":
    # This must be here or nothing happens when you run `python3 final_project.py`
    main()
