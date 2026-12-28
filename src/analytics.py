import pandas as pd
import numpy as np

def calculate_sma(df, period=20):
    """
    Calculate Simple Moving Average (SMA).

    Parameters:
        df     : Stock price DataFrame
        period : Number of days used for average

    Returns:
        DataFrame with SMA column
    """

    df["SMA"] = df["Close"].rolling(window=period).mean()

    return df


def calculate_ema(df, period=20):
    """
    Calculate Exponential Moving Average (EMA).
    """

    df["EMA"] = df["Close"].ewm(
        span=period,
        adjust=False
    ).mean()

    return df


def calculate_rsi(df, period=14):
    """
    Calculate Relative Strength Index (RSI).
    """

    delta = df["Close"].diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    average_gain = gain.rolling(window=period).mean()
    average_loss = loss.rolling(window=period).mean()

    rs = average_gain / average_loss

    df["RSI"] = 100 - (100 / (1 + rs))

    return df


def calculate_daily_return(df):
    """
    Calculate daily percentage return.
    """

    df["Daily_Return"] = df["Close"].pct_change() * 100

    return df


def calculate_volatility(df, period=20):
    df["Volatility"] = (
        df["Daily_Return"]
        .rolling(window=period)
        .std()
        * np.sqrt(252)
    )

    return df