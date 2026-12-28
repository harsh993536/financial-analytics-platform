from market_data import get_stock_data
from analytics import (
    calculate_daily_return,
    calculate_ema,
    calculate_rsi,
    calculate_sma,
    calculate_volatility
)


symbol = "TMPV.NS"

df = get_stock_data(symbol)

df = calculate_sma(df)
df = calculate_ema(df)
df = calculate_rsi(df)
df = calculate_daily_return(df)
df = calculate_volatility(df)

print("\n========== SMA + EMA + RSI + DAILY_RETURN + VOLATILITY ANALYSIS ==========\n")

print(
    df[
        ["timestamp", "Close", "SMA", "EMA", "RSI", "Daily_Return", "Volatility"]
    ].tail(10)
)