# Cross-Asset Exception Monitor

A system that tracks five financial instruments daily, flags statistically
unusual price and volume days, checks correlations between assets, and
generates a short automated analyst note. Built across SQL, Python, and
Power BI.

## Files
- 1_fetch_data.py — pulls daily price/volume data from Yahoo Finance
- 2_exception_queries.sql — flags price and volume anomalies using rolling
  20-day averages and standard deviation
- 3_analysis_and_note.py — computes rolling correlations between assets and
  writes a plain-English daily note
- cross_asset_monitor.pbix — Power BI dashboard visualizing prices,
  exceptions, and correlations
