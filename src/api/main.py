
from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from src.database.connection import engine

from src.api.auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_user_id_from_token
)


# ==========================================
# APPLICATION
# ==========================================

app = FastAPI(
    title="Financial Analytics Platform",
    description="Stock Market Analytics and Portfolio Management API",
    version="1.0.0"
)

security = HTTPBearer()


# ==========================================
# REQUEST MODELS
# ==========================================

class UserRegister(BaseModel):
    username: str = Field(min_length=3, max_length=100)
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    email: str
    password: str


# ==========================================
# AUTHENTICATION DEPENDENCY
# ==========================================

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    return get_user_id_from_token(credentials.credentials)


# ==========================================
# ROOT API
# ==========================================

@app.get("/")
def home():
    return {
        "message": "Financial Analytics Platform API",
        "version": "1.0.0"
    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/health")
def health_check():

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected"
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )


# ==========================================
# USER REGISTRATION
# ==========================================

@app.post("/register", status_code=201)
def register(user: UserRegister):

    query = text("""
        INSERT INTO users (
            username,
            email,
            password_hash
        )
        VALUES (
            :username,
            :email,
            :password_hash
        )
        RETURNING id;
    """)

    try:

        with engine.begin() as connection:

            result = connection.execute(
                query,
                {
                    "username": user.username.strip(),
                    "email": user.email.strip().lower(),
                    "password_hash": hash_password(
                        user.password
                    )
                }
            )

            user_id = result.scalar_one()

        return {
            "message": "User registered successfully",
            "user_id": user_id
        }

    except IntegrityError:

        raise HTTPException(
            status_code=409,
            detail="Username or email already exists"
        )


# ==========================================
# USER LOGIN
# ==========================================

@app.post("/login")
def login(user: UserLogin):

    query = text("""
        SELECT id, username, password_hash
        FROM users
        WHERE email = :email;
    """)

    with engine.connect() as connection:

        result = connection.execute(
            query,
            {"email": user.email.strip().lower()}
        ).mappings().first()

    if not result or not verify_password(
        user.password,
        result["password_hash"]
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = create_access_token(result["id"])

    return {
        "message": "Login successful",
        "username": result["username"],
        "access_token": token,
        "token_type": "bearer"
    }


# ==========================================
# CURRENT USER
# ==========================================

@app.get("/me")
def current_user(
    user_id: int = Depends(get_current_user)
):

    query = text("""
        SELECT id, username, email, created_at
        FROM users
        WHERE id = :user_id;
    """)

    with engine.connect() as connection:

        user = connection.execute(
            query,
            {"user_id": user_id}
        ).mappings().first()

    if not user:

        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return dict(user)


# ==========================================
# STOCK HISTORICAL DATA
# ==========================================

@app.get("/stocks/{symbol}/history")
def stock_history(symbol: str):

    symbol = symbol.strip().upper()

    query = text("""
        SELECT
            symbol,
            timestamp,
            open_price,
            high_price,
            low_price,
            close_price,
            volume
        FROM market_data
        WHERE symbol = :symbol
        ORDER BY timestamp ASC;
    """)

    with engine.connect() as connection:

        rows = connection.execute(
            query,
            {"symbol": symbol}
        ).mappings().all()

    if not rows:

        raise HTTPException(
            status_code=404,
            detail=f"No market data found for {symbol}"
        )

    data = [dict(row) for row in rows]

    return {
        "symbol": symbol,
        "total_records": len(data),
        "data": data
    }



# ==========================================
# PORTFOLIO REQUEST MODEL
# ==========================================

from decimal import Decimal


class PortfolioStock(BaseModel):

    symbol: str = Field(min_length=1, max_length=20)
    quantity: Decimal = Field(
        gt=0, max_digits=15, decimal_places=4
    )
    buy_price: Decimal = Field(
        gt=0, max_digits=15, decimal_places=4
    )


# ==========================================
# ADD STOCK
# ==========================================

@app.post("/portfolio", status_code=201)
def add_stock(
    stock: PortfolioStock,
    user_id: int = Depends(get_current_user)
):

    query = text("""
        INSERT INTO portfolio (
            user_id,
            symbol,
            quantity,
            buy_price
        )
        VALUES (
            :user_id,
            :symbol,
            :quantity,
            :buy_price
        )
        RETURNING id;
    """)

    with engine.begin() as connection:

        stock_id = connection.execute(
            query,
            {
                "user_id": user_id,
                "symbol": stock.symbol.strip().upper(),
                "quantity": stock.quantity,
                "buy_price": stock.buy_price
            }
        ).scalar_one()

    return {
        "message": "Stock added successfully",
        "id": stock_id
    }


# ==========================================
# VIEW PORTFOLIO
# ==========================================

@app.get("/portfolio")
def get_portfolio(
    user_id: int = Depends(get_current_user)
):

    query = text("""
        SELECT id, symbol, quantity,
               buy_price, created_at
        FROM portfolio
        WHERE user_id = :user_id
        ORDER BY created_at DESC;
    """)

    with engine.connect() as connection:

        rows = connection.execute(
            query,
            {"user_id": user_id}
        ).mappings().all()

    return {
        "total_records": len(rows),
        "data": [dict(row) for row in rows]
    }


# ==========================================
# UPDATE STOCK
# ==========================================

@app.put("/portfolio/{stock_id}")
def update_stock(
    stock_id: int,
    stock: PortfolioStock,
    user_id: int = Depends(get_current_user)
):

    query = text("""
        UPDATE portfolio
        SET symbol = :symbol,
            quantity = :quantity,
            buy_price = :buy_price
        WHERE id = :stock_id
          AND user_id = :user_id
        RETURNING id;
    """)

    with engine.begin() as connection:

        updated = connection.execute(
            query,
            {
                "stock_id": stock_id,
                "user_id": user_id,
                "symbol": stock.symbol.strip().upper(),
                "quantity": stock.quantity,
                "buy_price": stock.buy_price
            }
        ).scalar_one_or_none()

        if updated is None:

            raise HTTPException(
                status_code=404,
                detail="Portfolio record not found"
            )

    return {
        "message": "Stock updated successfully"
    }


# ==========================================
# DELETE STOCK
# ==========================================

@app.delete("/portfolio/{stock_id}")
def delete_stock(
    stock_id: int,
    user_id: int = Depends(get_current_user)
):

    query = text("""
        DELETE FROM portfolio
        WHERE id = :stock_id
          AND user_id = :user_id
        RETURNING id;
    """)

    with engine.begin() as connection:

        deleted = connection.execute(
            query,
            {
                "stock_id": stock_id,
                "user_id": user_id
            }
        ).scalar_one_or_none()

        if deleted is None:

            raise HTTPException(
                status_code=404,
                detail="Portfolio record not found"
            )

    return {
        "message": "Stock deleted successfully"
    }


# ==========================================
# PORTFOLIO PERFORMANCE ANALYTICS
# ==========================================

@app.get("/portfolio/performance")
def portfolio_performance(
    user_id: int = Depends(get_current_user)
):

    query = text("""
        SELECT
            p.id,
            p.symbol,
            p.quantity,
            p.buy_price,
            m.close_price AS current_price,
            m.timestamp AS price_timestamp

        FROM portfolio p

        LEFT JOIN LATERAL (
            SELECT close_price, timestamp
            FROM market_data
            WHERE symbol = p.symbol
              AND close_price IS NOT NULL
            ORDER BY timestamp DESC
            LIMIT 1
        ) m ON TRUE

        WHERE p.user_id = :user_id
        ORDER BY p.id;
    """)

    with engine.connect() as connection:

        rows = connection.execute(
            query,
            {"user_id": user_id}
        ).mappings().all()

    total_investment = Decimal("0")
    total_market_value = Decimal("0")
    priced_investment = Decimal("0")
    missing_prices = 0

    holdings = []

    for row in rows:

        quantity = Decimal(str(row["quantity"]))
        buy_price = Decimal(str(row["buy_price"]))

        investment = quantity * buy_price

        total_investment += investment

        current_price = row["current_price"]

        if current_price is None:

            missing_prices += 1

            holdings.append({
                "id": row["id"],
                "symbol": row["symbol"],
                "quantity": float(quantity),
                "buy_price": float(buy_price),
                "investment": round(float(investment), 2),
                "current_price": None,
                "market_value": None,
                "profit_loss": None,
                "return_percentage": None,
                "price_timestamp": None,
                "status": "Market data unavailable"
            })

            continue

        current_price = Decimal(str(current_price))

        market_value = quantity * current_price

        profit_loss = market_value - investment

        return_percentage = (
            profit_loss / investment * 100
            if investment > 0 else Decimal("0")
        )

        total_market_value += market_value
        priced_investment += investment

        holdings.append({
            "id": row["id"],
            "symbol": row["symbol"],
            "quantity": float(quantity),
            "buy_price": float(buy_price),
            "current_price": float(current_price),
            "investment": round(float(investment), 2),
            "market_value": round(float(market_value), 2),
            "profit_loss": round(float(profit_loss), 2),
            "return_percentage": round(
                float(return_percentage), 2
            ),
            "price_timestamp": row["price_timestamp"]
        })

    total_profit_loss = (
        total_market_value - priced_investment
    )

    total_return = (
        total_profit_loss / priced_investment * 100
        if priced_investment > 0 else Decimal("0")
    )

    return {
        "total_holdings": len(holdings),
        "total_investment": round(
            float(total_investment), 2
        ),
        "priced_investment": round(
            float(priced_investment), 2
        ),
        "total_market_value": round(
            float(total_market_value), 2
        ),
        "total_profit_loss": round(
            float(total_profit_loss), 2
        ),
        "total_return_percentage": round(
            float(total_return), 2
        ),
        "missing_prices": missing_prices,
        "valuation_complete": missing_prices == 0,
        "holdings": holdings
    }
