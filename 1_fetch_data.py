"""
Step 1: Pull daily price and volume data for five assets from Yahoo Finance
and save it into a single SQLite database file (market_data.db).

Run this with: python 1_fetch_data.py
"""

import sqlite3
import yfinance as yf
import pandas as pd

# Change these tickers to whatever five assets you want to track.
# Find a ticker by searching the asset name on finance.yahoo.com
# and copying the symbol from the page.
TICKERS = {
    "^NSEI": "Nifty 50",
    "INR=X": "USD/INR",
    "GC=F": "Gold Futures",
    "^GSPC": "S&P 500",
    "^TNX": "US 10Y Yield",
}

PERIOD = "2y"  # two years of daily history

def fetch_all():
    all_rows = []
    for ticker, label in TICKERS.items():
        print(f"Downloading {label} ({ticker})...")
        data = yf.download(ticker, period=PERIOD, interval="1d", progress=False)
        data = data.reset_index()
        data["ticker"] = ticker
        data["label"] = label
        # Keep only the columns we need and rename them to simple lowercase names
        data = data[["Date", "ticker", "label", "Open", "High", "Low", "Close", "Volume"]]
        data.columns = ["date", "ticker", "label", "open", "high", "low", "close", "volume"]
        all_rows.append(data)
    return pd.concat(all_rows, ignore_index=True)

def save_to_db(df, db_path="market_data.db"):
    conn = sqlite3.connect(db_path)
    df.to_sql("prices", conn, if_exists="replace", index=False)
    conn.close()
    print(f"Saved {len(df)} rows to {db_path}, table 'prices'.")

if __name__ == "__main__":
    df = fetch_all()
    save_to_db(df)
    print("Done. Open market_data.db in DB Browser for SQLite to check it.")
