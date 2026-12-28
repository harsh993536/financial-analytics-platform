import yfinance as yf
import pandas as pd


def get_stock_data(symbol):
    ticker = yf.Ticker(symbol)

    df = ticker.history(
        period="1mo",
        interval="1d"
    )

    if df.empty:
        raise ValueError(f"No data found for {symbol}")

    df = df.reset_index()

    df = df[
        ["Date", "Open", "High", "Low", "Close", "Volume"]
    ]

    df.rename(
        columns={"Date": "timestamp"},
        inplace=True
    )

    return df


if __name__ == "__main__":

    symbol = "TMPV.NS"

    df = get_stock_data(symbol)

    print("\n========== LATEST STOCK DATA ==========\n")
    print(df.tail())

    latest = df.iloc[-1]

    print("\n========== STOCK SUMMARY ==========\n")
    print("Stock:", symbol)
    print("Latest Price:", latest["Close"])
    print("Day High:", latest["High"])
    print("Day Low:", latest["Low"])
    print("Volume:", latest["Volume"])