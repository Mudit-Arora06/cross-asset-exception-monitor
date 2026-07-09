-- Step 2: Flag exception days for each asset.
-- Run this in DB Browser for SQLite, in the "Execute SQL" tab,
-- after 1_fetch_data.py has created market_data.db.

-- First, build a working table with daily returns and rolling stats per ticker.
DROP TABLE IF EXISTS daily_stats;

CREATE TABLE daily_stats AS
WITH returns AS (
    SELECT
        ticker,
        label,
        date,
        close,
        volume,
        (close - LAG(close) OVER (PARTITION BY ticker ORDER BY date))
            / LAG(close) OVER (PARTITION BY ticker ORDER BY date) AS daily_return
    FROM prices
),
rolling AS (
    SELECT
        ticker,
        label,
        date,
        close,
        volume,
        daily_return,
        AVG(daily_return) OVER (
            PARTITION BY ticker ORDER BY date
            ROWS BETWEEN 20 PRECEDING AND 1 PRECEDING
        ) AS avg_return_20d,
        -- SQLite has no built-in STDEV, so it's computed manually below
        AVG(volume) OVER (
            PARTITION BY ticker ORDER BY date
            ROWS BETWEEN 20 PRECEDING AND 1 PRECEDING
        ) AS avg_volume_20d
    FROM returns
)
SELECT * FROM rolling;

-- Now compute rolling standard deviation of returns per ticker.
-- SQLite doesn't have STDEV built in, so this approximates it
-- using the variance formula over the same 20-day window.
DROP TABLE IF EXISTS daily_stats_std;

CREATE TABLE daily_stats_std AS
SELECT
    a.ticker,
    a.label,
    a.date,
    a.close,
    a.volume,
    a.daily_return,
    a.avg_return_20d,
    a.avg_volume_20d,
    SQRT(
        AVG((b.daily_return - a.avg_return_20d) * (b.daily_return - a.avg_return_20d))
    ) AS stdev_return_20d
FROM daily_stats a
JOIN daily_stats b
    ON a.ticker = b.ticker
    AND b.date BETWEEN DATE(a.date, '-28 days') AND DATE(a.date, '-1 days')
GROUP BY a.ticker, a.date;

-- Finally, flag exceptions: a price move more than 2 standard deviations
-- from its recent average, or volume more than 50% above its recent average.
DROP TABLE IF EXISTS exceptions;

CREATE TABLE exceptions AS
SELECT
    ticker,
    label,
    date,
    close,
    daily_return,
    stdev_return_20d,
    volume,
    avg_volume_20d,
    CASE
        WHEN ABS(daily_return - avg_return_20d) > 2 * stdev_return_20d THEN 1
        ELSE 0
    END AS price_exception,
    CASE
        WHEN volume > 1.5 * avg_volume_20d THEN 1
        ELSE 0
    END AS volume_exception
FROM daily_stats_std
WHERE stdev_return_20d IS NOT NULL;

-- Quick check: see the most recent flagged days
SELECT * FROM exceptions
WHERE price_exception = 1 OR volume_exception = 1
ORDER BY date DESC
LIMIT 20;
