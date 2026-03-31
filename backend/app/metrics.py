from __future__ import annotations

import numpy as np
import pandas as pd


def add_metrics(df: pd.DataFrame) -> pd.DataFrame:
    df = df.sort_values("date").copy()
    df["daily_return"] = (df["close"] - df["open"]) / df["open"]
    df["ma7"] = df["close"].rolling(7, min_periods=1).mean()
    df["ma30"] = df["close"].rolling(30, min_periods=1).mean()
    df["high52"] = df["high"].rolling(252, min_periods=1).max()
    df["low52"] = df["low"].rolling(252, min_periods=1).min()

    # Custom creativity metric: volatility-aware momentum sentiment.
    df["volatility_score"] = df["daily_return"].rolling(14, min_periods=2).std() * np.sqrt(252)
    df["momentum_7d"] = df["close"].pct_change(7)
    df["sentiment_index"] = df["momentum_7d"] / (1 + df["volatility_score"].abs())

    # Extra analytics for "advanced" feel.
    df["trend_strength"] = np.where(df["ma30"] != 0, (df["ma7"] / df["ma30"]) - 1, 0.0)
    denom = df["high52"] - df["low52"]
    df["position_52w"] = np.where(denom != 0, (df["close"] - df["low52"]) / denom, 0.0)
    df = df.fillna(0)
    return df


def make_summary(df: pd.DataFrame) -> dict:
    latest = df.iloc[-1]
    latest_vol = float(latest["volatility_score"])
    if latest_vol < 0.15:
        vol_level = "Low"
    elif latest_vol < 0.30:
        vol_level = "Medium"
    else:
        vol_level = "High"
    return {
        "symbol": latest["symbol"],
        "high_52_week": float(df["high52"].iloc[-1]),
        "low_52_week": float(df["low52"].iloc[-1]),
        "average_close": float(df["close"].mean()),
        "latest_close": float(latest["close"]),
        "latest_sentiment_index": float(latest["sentiment_index"]),
        "latest_volatility_score": float(latest["volatility_score"]),
        "latest_trend_strength": float(latest["trend_strength"]),
        "position_52w": float(latest["position_52w"]),
        "volatility_level": vol_level,
    }


def compare_stocks(df1: pd.DataFrame, df2: pd.DataFrame, symbol1: str, symbol2: str) -> dict:
    s1 = df1[["date", "close", "daily_return"]].rename(
        columns={"close": "close_1", "daily_return": "return_1"}
    )
    s2 = df2[["date", "close", "daily_return"]].rename(
        columns={"close": "close_2", "daily_return": "return_2"}
    )
    merged = s1.merge(s2, on="date", how="inner").sort_values("date")
    if merged.empty:
        return {
            "symbol1": symbol1,
            "symbol2": symbol2,
            "correlation": 0.0,
            "outperformance_days_symbol1": 0,
            "beta_symbol1_vs_symbol2": 0.0,
            "max_drawdown_symbol1": 0.0,
            "max_drawdown_symbol2": 0.0,
            "series": [],
        }

    merged["norm_1"] = merged["close_1"] / merged["close_1"].iloc[0] * 100
    merged["norm_2"] = merged["close_2"] / merged["close_2"].iloc[0] * 100

    # Beta: how much symbol1 moves relative to symbol2 (using returns).
    var2 = float(merged["return_2"].var() or 0.0)
    beta = float((merged["return_1"].cov(merged["return_2"]) / var2) if var2 != 0 else 0.0)

    def max_drawdown(series: pd.Series) -> float:
        running_max = series.cummax()
        dd = series / running_max - 1.0
        return float(dd.min() or 0.0)

    return {
        "symbol1": symbol1,
        "symbol2": symbol2,
        "correlation": float(merged["return_1"].corr(merged["return_2"]) or 0.0),
        "outperformance_days_symbol1": int((merged["norm_1"] > merged["norm_2"]).sum()),
        "beta_symbol1_vs_symbol2": beta,
        "max_drawdown_symbol1": max_drawdown(merged["close_1"]),
        "max_drawdown_symbol2": max_drawdown(merged["close_2"]),
        "series": [
            {
                "date": row.date.strftime("%Y-%m-%d"),
                "symbol1_normalized": float(row.norm_1),
                "symbol2_normalized": float(row.norm_2),
            }
            for row in merged.itertuples()
        ],
    }


def predict_next_close(df: pd.DataFrame, horizon: int = 7, train_days: int = 60) -> list:
    """
    Very lightweight "ML" forecast: fit a straight line to the last `train_days`
    closing prices and extrapolate next `horizon` business days.
    """
    df = df.sort_values("date").copy()
    if len(df) < 10:
        return []

    train = df.tail(train_days)
    x = np.arange(len(train), dtype=float)
    y = train["close"].to_numpy(dtype=float)

    # Linear regression via least squares.
    slope, intercept = np.polyfit(x, y, 1)

    x_future = np.arange(len(train), len(train) + horizon, dtype=float)
    y_pred = slope * x_future + intercept

    last_date = train["date"].iloc[-1]
    future_dates = pd.bdate_range(start=last_date, periods=horizon + 1)[1:]
    return [
        {"date": d.strftime("%Y-%m-%d"), "predicted_close": float(p)}
        for d, p in zip(future_dates, y_pred)
    ]
