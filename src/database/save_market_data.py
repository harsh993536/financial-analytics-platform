
import pandas as pd
import yfinance as yf

from sqlalchemy import text
from src.database.connection import engine


def fetch_stock_data(symbol, period="6mo"):

    ticker = yf.Ticker(symbol)

    df = ticker.history(
        period=period,
        interval="1d",
        auto_adjust=False
    )

    if df.empty:
        raise ValueError(f"No data found for {symbol}")

    df = df.reset_index()

    return df


def save_to_database(df, symbol):

    insert_query = text("""
        INSERT INTO market_data (
            symbol,
            timestamp,
            open_price,
            high_price,
            low_price,
            close_price,
            volume
        )
        VALUES (
            :symbol,
            :timestamp,
            :open_price,
            :high_price,
            :low_price,
            :close_price,
            :volume
        )
        ON CONFLICT (symbol, timestamp)
        DO NOTHING;
    """)

    records = []

    date_column = (
        "Date" if "Date" in df.columns else "Datetime"
    )

    for _, row in df.iterrows():

        timestamp = pd.to_datetime(row[date_column])

        if timestamp.tzinfo is None:
            timestamp = timestamp.tz_localize("UTC")

        records.append({
            "symbol": symbol,
            "timestamp": timestamp.to_pydatetime(),
            "open_price": float(row["Open"]),
            "high_price": float(row["High"]),
            "low_price": float(row["Low"]),
            "close_price": float(row["Close"]),
            "volume": (
                int(row["Volume"])
                if pd.notna(row["Volume"])
                else None
            )
        })

    if not records:
        print("No valid records to save.")
        return

    with engine.begin() as connection:

        connection.execute(
            insert_query,
            records
        )

    print(f"{len(records)} records processed for {symbol}.")


if __name__ == "__main__":

    symbols = [
        "TMPV.NS",
        "INFY.NS",
        "TCS.NS"
    ]

    successful = 0
    failed = 0

    print("=" * 50)
    print("AUTOMATIC MARKET DATA UPDATE")
    print("=" * 50)

    for symbol in symbols:

        try:

            print(f"\nFetching data for {symbol}...")

            df = fetch_stock_data(
                symbol,
                period="6mo"
            )

            save_to_database(df, symbol)

            successful += 1

            print(f"{symbol}: Update successful")

        except Exception as e:

            failed += 1

            print(f"{symbol}: Update failed")
            print("Error:", e)

    print("\n" + "=" * 50)
    print("UPDATE SUMMARY")
    print("=" * 50)

    print(f"Total stocks: {len(symbols)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")

    if failed:
        raise SystemExit(1)

    print("Market data update completed!")
