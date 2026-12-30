# FinAnalytics — Financial Analytics Platform

A cloud-deployed, full-stack financial analytics platform built using Python, FastAPI, Streamlit and PostgreSQL for historical stock market analysis, simulated portfolio management and quantitative risk assessment.

## Live Demo

- [Launch FinAnalytics](https://financial-analytics-dashboard-qp24.onrender.com)
- [REST API Documentation](https://financial-analytics-platform-6n6r.onrender.com/docs)

## Key Features

- Modern, interactive fintech-inspired interface
- User registration and secure password hashing
- JWT-based authentication
- Historical stock market analysis
- Interactive candlestick charts
- SMA, EMA and RSI technical indicators
- Simulated portfolio management
- Profit and loss calculations
- Multi-stock performance comparison
- Portfolio risk and volatility analysis
- CSV report downloads
- Automated cloud-based market data updates

## Project Screenshots

### 1. Landing Page
![Landing Page](screenshots/home.png.png)

### 2. User Authentication
![Login Page](screenshots/login.png.png)

### 3. Market Analytics
![Market Analytics](screenshots/market-analytics.png.png)

### 4. Portfolio Management
![Portfolio Management](screenshots/portfolio.png.png)

### 5. Stock Comparison
![Stock Comparison](screenshots/stock-comparison.png.png)

### 6. Portfolio Risk Analytics
![Risk Analytics](screenshots/risk-analytics.png.png)

## Technology Stack

| Layer | Technology |
|---|---|
| Programming | Python |
| Frontend | Streamlit |
| Backend | FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Authentication | JWT |
| Data Processing | Pandas, NumPy |
| Visualization | Plotly |
| Market Data | yfinance |
| Cloud Database | Neon |
| Deployment | Render |
| Automation | GitHub Actions |
| Version Control | Git and GitHub |

## System Architecture

```mermaid
flowchart TD
    U[User] --> F[Streamlit Frontend]
    F --> A[FastAPI REST API]
    A --> J[JWT Authentication]
    A --> D[(Neon PostgreSQL)]
    G[GitHub Actions] --> P[Python Data Pipeline]
    Y[Market Data Source] --> P
    P --> D
```

## Automated Market Data Pipeline

The platform uses GitHub Actions to automate historical market data collection and database updates.

- Scheduled execution: Monday to Friday
- Scheduled time: 6:00 PM IST
- Manual workflow execution supported
- Secure database configuration through GitHub Secrets
- Automated update summary and failure reporting

### Initial Cloud Workflow Test

| Metric | Result |
|---|---|
| Stocks processed | 3 |
| Historical records processed | 378 |
| Successful stock updates | 3 |
| Failed stock updates | 0 |
| Workflow execution time | 37 seconds |

Currently configured stock symbols: TMPV.NS, INFY.NS and TCS.NS.

## REST API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /register | Register a user |
| POST | /login | Authenticate a user |
| GET | /me | Retrieve authenticated user |
| GET | /stocks/{symbol}/history | Retrieve historical stock data |
| GET | /portfolio | Retrieve portfolio holdings |
| POST | /portfolio | Add portfolio holding |
| PUT | /portfolio/{id} | Update holding |
| DELETE | /portfolio/{id} | Delete holding |
| GET | /portfolio/performance | Portfolio performance analysis |

## Project Structure

```text
financial-analytics-platform/
├── .github/
│   └── workflows/
│       └── market-data-update.yml
├── src/
│   ├── api/
│   │   ├── main.py
│   │   └── auth.py
│   ├── database/
│   │   ├── connection.py
│   │   └── save_market_data.py
│   ├── analytics.py
│   └── dashboard.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Local Installation

Clone the repository:

```bash
git clone https://github.com/harsh993536/financial-analytics-platform.git
cd financial-analytics-platform
```

Create a Python virtual environment and install the required application dependencies.

Configure the following environment variables securely:

```env
DATABASE_URL=your_postgresql_connection_url
JWT_SECRET=your_secure_random_secret
API_URL=http://127.0.0.1:8000
```

Initialize the required PostgreSQL database tables.

Start the backend:

```bash
python -m uvicorn src.api.main:app --reload
```

Start the frontend in a separate terminal:

```bash
python -m streamlit run src/dashboard.py
```

## Future Enhancements

- Expanded market data coverage
- AI-assisted historical data analysis
- Advanced portfolio simulations
- PDF analytics reports
- Automated application testing
- Additional security enhancements

## Developer

**Harsh Arjariya**

B.Tech Computer Science and Engineering — Artificial Intelligence and Machine Learning

Chandigarh University | Batch 2025–2029

- [GitHub](https://github.com/harsh993536)
- [LinkedIn](https://www.linkedin.com/in/harsh-arjariya-8a8831378/)

## Disclaimer

FinAnalytics is an educational financial analytics and portfolio simulation project. It does not execute real trades or provide investment recommendations. Market data may be delayed or incomplete. The application is not intended for production financial decision-making.

---
Built with Python, data analytics and cloud technologies.
