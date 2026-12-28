
from sqlalchemy import text

from src.database.connection import engine
from src.database.models import Base, User, Portfolio


create_table_query = """
CREATE TABLE IF NOT EXISTS market_data (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    open_price NUMERIC(15, 4),
    high_price NUMERIC(15, 4),
    low_price NUMERIC(15, 4),
    close_price NUMERIC(15, 4),
    volume BIGINT,
    UNIQUE(symbol, timestamp)
);
"""


try:
    # Create existing market_data table
    with engine.begin() as connection:
        connection.execute(text(create_table_query))

    # Create users and portfolio tables
    Base.metadata.create_all(bind=engine)

    print("All database tables created successfully! ✅")

except Exception as e:
    print("Table creation failed ❌")
    print("Error:", e)

finally:
    engine.dispose()
