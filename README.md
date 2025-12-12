# Stock Market Trader

This repository contains an automated stock trading system built for the DATA 5500 final project. The system:

- Fetches daily OHLCV price data from a web JSON API (Yahoo Finance chart endpoint).
- Stores historical data as CSV files on an AWS EC2 server.
- Runs three trading strategies (mean reversion, simple moving average crossover, breakout) on 10 stocks.
- Supports short selling and tracks profit, Sharpe ratio, and max drawdown.
- Submits paper trade orders to an Alpaca paper trading account when the strategies signal a buy or sell on the most recent day.
- Saves all results to a `results.json` file.
- Is scheduled to run every weekday at 9:00am Eastern Time using `cron`.

The main project code and data are under the `final_project/` folder.
