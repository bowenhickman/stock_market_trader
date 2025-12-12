# Final Project Structure

- `src/` – Python source code  
  - `final_project.py` – main entry point  
  - `data_fetch.py` – JSON API data download and CSV update  
  - `strategies.py` – trading strategy implementations  
  - `alpaca_client.py` – Alpaca paper trading client  
  - `config.py` – configuration (tickers, paths, env vars)

- `data/` – stored OHLCV data for each ticker (CSV files)

- `results/` – `results.json` with performance metrics and the best stock/strategy

- `notebooks/` – optional Jupyter notebooks for exploration or reporting.
