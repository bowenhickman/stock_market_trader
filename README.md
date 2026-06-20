# Stock Market Trader

An automated stock trading system that downloads daily market data, runs three
trading strategies against it, and places simulated (paper) trades through a
brokerage API. Built as the final project for DATA 5500.

The system is designed to run on its own every weekday: it pulls fresh prices,
decides whether to buy or sell each stock, records how each strategy performed,
and submits paper orders without any manual input.

## What It Does

- **Pulls market data** for 10 large-cap stocks (Apple, Microsoft, Amazon,
  Google, Meta, JPMorgan, ExxonMobil, Johnson & Johnson, Procter & Gamble, and
  Nvidia) from the Yahoo Finance price API.
- **Stores the data** as CSV files so each run only needs to add the newest
  prices instead of re-downloading everything.
- **Runs three trading strategies** — mean reversion, moving-average crossover,
  and breakout — and supports both buying (long) and short selling.
- **Measures performance** for every strategy and stock, tracking total profit,
  Sharpe ratio, and maximum drawdown.
- **Places paper trades** through an Alpaca paper trading account when a strategy
  signals a buy or sell on the most recent trading day, so no real money is at
  risk.
- **Saves the results** to a `results.json` file, including the single
  best-performing stock-and-strategy combination.
- **Runs automatically** every weekday at 9:00 AM Eastern Time using a `cron`
  schedule.

## The Trading Strategies

Each strategy looks at recent price history and produces one of three signals:
buy, sell, or hold.

- **Mean reversion** — assumes a stock that moves sharply away from its recent
  average tends to drift back. It buys when the price is unusually low (more than
  one standard deviation below its 20-day average) and sells/shorts when it is
  unusually high.
- **Moving-average crossover** — compares a fast 20-day average to a slower
  50-day average. It buys when the fast average is above the slow one (an uptrend)
  and sells when it falls below (a downtrend).
- **Breakout** — buys when a stock closes at a new 60-day high and sells when it
  closes at a new 60-day low, on the idea that breaking past recent extremes can
  signal momentum.

## How It Works

1. **Update data** — for each stock, download the latest daily prices and merge
   them into that stock's CSV file. If the data source is unavailable or rate
   limited, the system falls back to the existing CSV, and as a last resort
   generates a synthetic price series so a run never fails outright.
2. **Run strategies** — apply all three strategies to each stock's full price
   history and back-test the results, allowing short positions.
3. **Score performance** — calculate total profit, an annualized Sharpe ratio,
   and the maximum drawdown for every strategy-and-stock pair, then pick the best
   overall performer.
4. **Place orders** — check the most recent day's signal for each strategy and
   stock, and submit a matching paper buy or sell order through Alpaca.
5. **Save results** — write everything to `results.json` for review.

## Project Structure

```
final_project/
├── src/
│   ├── final_project.py   # Main entry point that runs the full workflow
│   ├── data_fetch.py      # Downloads price data and updates the CSV files
│   ├── strategies.py      # The three strategies and the back-testing engine
│   ├── alpaca_client.py   # Submits paper trade orders to Alpaca
│   └── config.py          # Tickers, file paths, strategy settings, and API keys
├── data/                  # Stored daily price data, one CSV per stock
├── results/               # results.json with performance metrics
└── notebooks/             # Optional notebooks for exploration and reporting
```

## Setup

**1. Install the dependencies**

```bash
pip install requests pandas numpy
```

**2. Add your API credentials**

The system reads credentials from environment variables so they are never stored
in the code. Create a free [Alpaca paper trading](https://alpaca.markets/) account
and set:

```bash
export ALPACA_API_KEY="your-key-here"
export ALPACA_API_SECRET="your-secret-here"
```

(An `.env` file is supported and is excluded from version control.)

## Running It

From the `final_project/src` directory:

```bash
python3 final_project.py
```

This downloads the latest data, runs every strategy on every stock, writes the
results, and submits any paper trades signaled for the most recent day.

## Running It Automatically

To run the system every weekday at 9:00 AM Eastern, add a `cron` entry:

```
0 9 * * 1-5  cd /path/to/final_project/src && /usr/bin/python3 final_project.py >> run.log 2>&1
```

## Results

Results are saved to `results/results.json`. Each entry records the strategy,
stock, total profit, Sharpe ratio, maximum drawdown, and the latest signal. The
file also calls out the single best-performing combination.

In testing across the 10 stocks, mean reversion was the only strategy that was
consistently profitable, posting positive returns on every stock with Sharpe
ratios of roughly 2.4 to 3.1, while the moving-average crossover and breakout
strategies were generally unprofitable over the same period.

## Notes

- All trades are **paper trades** — the system never uses real money.
- Performance figures come from a back-test on historical data and are not a
  prediction of future results.
