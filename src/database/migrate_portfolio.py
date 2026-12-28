
from sqlalchemy import text
from src.database.connection import engine


def migrate_portfolio():

    with engine.begin() as connection:

        connection.execute(text("""
            ALTER TABLE portfolio
            ADD COLUMN IF NOT EXISTS user_id INTEGER
            REFERENCES users(id);
        """))

        connection.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_portfolio_user_id
            ON portfolio(user_id);
        """))

        pending = connection.execute(text("""
            SELECT COUNT(*)
            FROM portfolio
            WHERE user_id IS NULL;
        """)).scalar()

        if pending == 0:

            connection.execute(text("""
                ALTER TABLE portfolio
                ALTER COLUMN user_id SET NOT NULL;
            """))

        else:
            print(f"Existing unassigned records: {pending}")
            print("Manual ownership verification required.")

    print("Portfolio migration completed successfully!")


if __name__ == "__main__":
    try:
        migrate_portfolio()

    except Exception as e:
        print("Migration failed:", e)
        raise
