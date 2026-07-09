"""
Step 3: Read the exceptions table, compute rolling correlations between
assets, and write a short plain-English note summarizing recent flagged days.

Run this with: python 3_analysis_and_note.py
(after 1_fetch_data.py and the SQL in 2_exception_queries.sql have both run)
"""

import sqlite3
import pandas as pd

DB_PATH = "market_data.db"

def load_data():
    conn = sqlite3.connect(DB_PATH)
    prices = pd.read_sql("SELECT * FROM prices", conn)
    exceptions = pd.read_sql("SELECT * FROM exceptions", conn)
    conn.close()
    return prices, exceptions

def compute_correlations(prices):
    # Pivot so each column is one asset's closing price, indexed by date
    pivot = prices.pivot(index="date", columns="label", values="close")
    returns = pivot.pct_change()
    corr = returns.tail(30).corr()  # last 30 trading days
    return corr

def write_note(exceptions, corr, out_path="daily_note.txt"):
    recent = exceptions[exceptions["date"] == exceptions["date"].max()]
    flagged = recent[(recent["price_exception"] == 1) | (recent["volume_exception"] == 1)]

    lines = []
    date = exceptions["date"].max()
    lines.append(f"Market note — {date}")

    if flagged.empty:
        lines.append("No assets crossed the exception threshold today.")
    else:
        for _, row in flagged.iterrows():
            direction = "up" if row["daily_return"] > 0 else "down"
            reason = []
            if row["price_exception"] == 1:
                reason.append(f"moved sharply {direction}")
            if row["volume_exception"] == 1:
                reason.append("traded on unusually high volume")
            lines.append(f"{row['label']}: {' and '.join(reason)}.")

    # Note the strongest pairwise correlation, excluding an asset with itself
    corr_unstacked = corr.where(~corr.isna()).unstack()
    corr_unstacked = corr_unstacked[corr_unstacked.index.get_level_values(0) != corr_unstacked.index.get_level_values(1)]
    if not corr_unstacked.empty:
        top_pair = corr_unstacked.abs().idxmax()
        top_value = corr_unstacked[top_pair]
        lines.append(
            f"Over the last 30 sessions, {top_pair[0]} and {top_pair[1]} have moved "
            f"together with a correlation of {top_value:.2f}."
        )

    note = "\n".join(lines)
    with open(out_path, "w") as f:
        f.write(note)
    print(note)
    print(f"\nSaved to {out_path}")

if __name__ == "__main__":
    prices, exceptions = load_data()
    corr = compute_correlations(prices)
    print("30-day correlation matrix:")
    print(corr.round(2))
    write_note(exceptions, corr)
