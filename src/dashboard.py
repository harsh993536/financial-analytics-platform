
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import requests
import pandas as pd
import streamlit as st
import plotly.graph_objects as go

from src.analytics import (
    calculate_sma,
    calculate_ema,
    calculate_rsi,
    calculate_daily_return,
    calculate_volatility
)


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Financial Analytics Platform",
    page_icon="📊",
    layout="wide"
)

import os

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")



# =========================================================
# PREMIUM FINTECH UI
# =========================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

/* Main background */

.stApp {
    background: radial-gradient(
        ellipse at top right,
        #14263d 0%,
        #0a1220 45%,
        #080e1c 100%
    );
    color: #f1f5f9;
    font-family: 'Inter', sans-serif;
}

.block-container {
    max-width: 1600px;
    padding: 3rem 2.5rem;
}

/* Header */

[data-testid="stHeader"] {
    background: transparent;
}

h1 {
    color: #f1f5f9 !important;
    font-size: 2.8rem !important;
    font-weight: 800 !important;
    letter-spacing: -1.5px;
}

h2, h3 {
    color: #e2e8f0 !important;
    font-weight: 700 !important;
}

/* Premium sidebar */

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #111f35,
        #080f1e
    );
    border-right: 1px solid #25364e;
}

[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #38bdf8 !important;
}

/* KPI cards */

[data-testid="stMetric"] {
    background: linear-gradient(
        135deg,
        #172a42,
        #101b2e
    );

    border: 1px solid #294461;
    border-radius: 18px;
    padding: 24px;
    min-height: 160px;

    box-shadow:
        0 8px 25px rgba(0, 0, 0, 0.25);

    transition:
        transform 0.25s ease,
        box-shadow 0.25s ease,
        border-color 0.25s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-6px);
    border-color: #38bdf8;

    box-shadow:
        0 10px 30px rgba(56,189,248,0.15);
}

[data-testid="stMetricValue"] {
    color: #f1f5f9 !important;
    font-size: 30px !important;
    font-weight: 700;
}

[data-testid="stMetricLabel"] p {
    color: #94a3b8 !important;
    font-size: 14px;
}

/* Chart containers */

[data-testid="stPlotlyChart"] {
    background: #111e32;
    border: 1px solid #253d59;
    border-radius: 18px;
    padding: 18px;
    margin-bottom: 20px;

    box-shadow:
        0 8px 25px rgba(0,0,0,0.15);
}

/* Modern buttons */

.stButton button,
.stFormSubmitButton button,
.stDownloadButton button {

    background: linear-gradient(
        135deg,
        #2563eb,
        #0891b2
    );

    color: white;
    border: 1px solid transparent;
    border-radius: 12px;
    font-weight: 600;
    padding: 0.6rem 1.2rem;

    transition: all 0.2s ease;
}

.stButton button:hover,
.stFormSubmitButton button:hover {

    transform: translateY(-2px);
    color: white;
    border-color: #7dd3fc;

    box-shadow:
        0 4px 20px rgba(37,99,235,0.35);
}

/* Forms */

[data-testid="stForm"] {
    background: #111e32;
    border: 1px solid #294461;
    border-radius: 18px;
    padding: 25px;
}

/* Data tables */

[data-testid="stDataFrame"] {
    border: 1px solid #253d59;
    border-radius: 14px;
    overflow: hidden;
}

/* Expanders */

[data-testid="stExpander"] {
    background: #111e32;
    border-radius: 14px;
}

/* Divider */

hr {
    border-color: #25364e !important;
}

/* Page animation */

@keyframes fadeIn {
    from {
        opacity: 0;
        transform: translateY(10px);
    }

    to {
        opacity: 1;
        transform: translateY(0);
    }
}

[data-testid="stMetric"],
[data-testid="stPlotlyChart"] {
    animation: fadeIn 0.5s ease-out;
}

/* Responsive layout */

@media (max-width: 768px) {

    .block-container {
        padding: 1rem;
    }

    h1 {
        font-size: 2rem !important;
    }

    [data-testid="stMetric"] {
        padding: 14px;
        min-height: 120px;
    }
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# SESSION STATE
# =========================================================

if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "username" not in st.session_state:
    st.session_state.username = None


# =========================================================
# AUTHENTICATION HEADERS
# =========================================================

def get_headers():

    return {
        "Authorization":
        f"Bearer {st.session_state.access_token}"
    }


# =========================================================
# LOGIN AND REGISTRATION PAGE
# =========================================================

def login_page():

    st.title("📊 Financial Analytics Platform")

    st.caption(
        "Stock Market Analytics and Portfolio Management"
    )

    login_tab, register_tab = st.tabs(
        ["Login", "Create Account"]
    )

    # LOGIN FORM

    with login_tab:

        with st.form("login_form"):

            email = st.text_input("Email")

            password = st.text_input(
                "Password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Login",
                use_container_width=True
            )

        if submitted:

            try:

                response = requests.post(
                    f"{API_URL}/login",
                    json={
                        "email": email,
                        "password": password
                    },
                    timeout=10
                )

                if response.status_code == 200:

                    result = response.json()

                    st.session_state.access_token = (
                        result["access_token"]
                    )

                    st.session_state.username = (
                        result["username"]
                    )

                    st.rerun()

                else:

                    st.error("Invalid email or password.")

            except requests.exceptions.RequestException:

                st.error("Backend connection failed.")

    # REGISTRATION FORM

    with register_tab:

        with st.form("register_form"):

            username = st.text_input("Username")

            email = st.text_input("Email Address")

            password = st.text_input(
                "Create Password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Create Account",
                use_container_width=True
            )

        if submitted:

            try:

                response = requests.post(
                    f"{API_URL}/register",
                    json={
                        "username": username,
                        "email": email,
                        "password": password
                    },
                    timeout=10
                )

                if response.status_code == 201:

                    st.success(
                        "Account created! Please login."
                    )

                else:

                    st.error(
                        response.json().get(
                            "detail",
                            "Registration failed"
                        )
                    )

            except requests.exceptions.RequestException:

                st.error("Backend connection failed.")


# =========================================================
# CHECK LOGIN
# =========================================================

if not st.session_state.access_token:

    login_page()

    st.stop()


# =========================================================
# VALIDATE JWT SESSION
# =========================================================

try:

    auth_response = requests.get(
        f"{API_URL}/me",
        headers=get_headers(),
        timeout=10
    )

    if auth_response.status_code in (401, 403, 404):

        st.session_state.clear()

        st.rerun()

    auth_response.raise_for_status()

except requests.exceptions.RequestException:

    st.error("Unable to connect to the backend.")

    st.stop()


# =========================================================
# USER SIDEBAR
# =========================================================

st.sidebar.success(
    f"Welcome, {st.session_state.username}"
)

if st.sidebar.button("Logout"):

    st.session_state.clear()

    st.rerun()


# =========================================================
# APPLICATION HEADER
# =========================================================

st.title("📊 Financial Analytics Platform")

st.caption(
    "Historical stock market analytics powered by "
    "FastAPI, PostgreSQL, Pandas and Plotly"
)


# =========================================================
# MARKET ANALYTICS PAGE
# =========================================================

def market_page():

    st.sidebar.header("⚙️ Stock Settings")

    symbol = st.sidebar.text_input(
        "Stock Symbol",
        value="TMPV.NS"
    ).strip().upper()

    period = st.sidebar.selectbox(
        "Historical Period",
        ["1mo", "3mo", "6mo", "1y"],
        index=2
    )

    refresh = st.sidebar.button("🔄 Refresh Data")

    if refresh:

        st.cache_data.clear()

        st.rerun()

    # =====================================================
    # LOAD STOCK DATA
    # =====================================================

    @st.cache_data(ttl=300)
    def load_data(symbol):

        url = f"{API_URL}/stocks/{symbol}/history"

        response = requests.get(
            url,
            timeout=10
        )

        response.raise_for_status()

        result = response.json()

        df = pd.DataFrame(result["data"])

        if df.empty:
            return None

        df["timestamp"] = pd.to_datetime(
            df["timestamp"],
            utc=True
        )

        df.rename(
            columns={
                "open_price": "Open",
                "high_price": "High",
                "low_price": "Low",
                "close_price": "Close",
                "volume": "Volume"
            },
            inplace=True
        )

        for column in [
            "Open", "High", "Low", "Close", "Volume"
        ]:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

        return (
            df.dropna(
                subset=[
                    "timestamp",
                    "Open",
                    "High",
                    "Low",
                    "Close"
                ]
            )
            .sort_values("timestamp")
            .reset_index(drop=True)
        )

    # =====================================================
    # FETCH STOCK DATA
    # =====================================================

    try:

        df = load_data(symbol)

        if df is None or df.empty:

            st.error(
                f"No market data available for {symbol}."
            )

            return

    except requests.exceptions.ConnectionError:

        st.error(
            "FastAPI backend is not running.\n\n"
            "Start it using:\n"
            "`python -m uvicorn src.api.main:app --reload`"
        )

        return

    except requests.exceptions.HTTPError:

        st.error(
            f"No data found for stock symbol: {symbol}"
        )

        return

    except Exception as e:

        st.error(f"Something went wrong: {e}")

        return

    # =====================================================
    # TECHNICAL ANALYTICS
    # =====================================================

    df = calculate_sma(df)

    df = calculate_ema(df)

    df = calculate_rsi(df)

    df = calculate_daily_return(df)

    df = calculate_volatility(df)

    # =====================================================
    # HISTORICAL PERIOD FILTER
    # =====================================================

    period_days = {
        "1mo": 31,
        "3mo": 93,
        "6mo": 186,
        "1y": 365
    }

    days = period_days[period]

    latest_date = df["timestamp"].max()

    start_date = latest_date - pd.Timedelta(days=days)

    df = df[
        df["timestamp"] >= start_date
    ].copy()

    latest = df.iloc[-1]

    current_price = float(latest["Close"])

    previous_price = (
        float(df.iloc[-2]["Close"])
        if len(df) > 1
        else None
    )

    daily_change = (
        (current_price - previous_price)
        / previous_price * 100
        if previous_price
        else None
    )

    change_label = (
        f"{daily_change:+.2f}%"
        if daily_change is not None
        else "N/A"
    )

    # =====================================================
    # MARKET STATUS
    # =====================================================

    rsi_value = latest["RSI"]

    if pd.isna(rsi_value):

        rsi_status = "Calculating"

    elif rsi_value > 70:

        rsi_status = "Overbought"

    elif rsi_value < 30:

        rsi_status = "Oversold"

    else:

        rsi_status = "Neutral"

    if (
        pd.isna(latest["EMA"])
        or pd.isna(latest["SMA"])
    ):

        trend = "N/A"

    elif latest["EMA"] > latest["SMA"]:

        trend = "Bullish"

    else:

        trend = "Bearish"

    # =====================================================
    # MARKET KPI CARDS
    # =====================================================

    st.subheader(f"📌 {symbol} Market Overview")

    st.caption(
        f"Latest stored observation: {latest['timestamp']}"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Latest Close",
        f"₹{current_price:,.2f}",
        change_label
    )

    if pd.isna(rsi_value):

        col2.metric("RSI", "N/A")

    else:

        col2.metric("RSI", f"{rsi_value:.2f}")

    volatility = latest["Volatility"]

    if pd.isna(volatility):

        col3.metric("Volatility", "N/A")

    else:

        col3.metric(
            "Volatility",
            f"{volatility:.2f}%"
        )

    col4.metric("Trend", trend)

    st.divider()

    # =====================================================
    # CANDLESTICK CHART
    # =====================================================

    st.subheader("🕯️ Price & Moving Averages")

    price_fig = go.Figure()

    price_fig.add_trace(
        go.Candlestick(
            x=df["timestamp"],
            open=df["Open"],
            high=df["High"],
            low=df["Low"],
            close=df["Close"],
            name="Price"
        )
    )

    price_fig.add_trace(
        go.Scatter(
            x=df["timestamp"],
            y=df["SMA"],
            mode="lines",
            name="SMA 20"
        )
    )

    price_fig.add_trace(
        go.Scatter(
            x=df["timestamp"],
            y=df["EMA"],
            mode="lines",
            name="EMA 20"
        )
    )

    price_fig.update_layout(
        height=500,
        template="plotly_dark",
        paper_bgcolor="#111e32",
        plot_bgcolor="#111e32",
        font=dict(
            family="Inter",
            color="#cbd5e1"
        ),
        xaxis_title="Date",
        yaxis_title="Price (₹)",
        xaxis=dict(gridcolor="#25364e"),
        yaxis=dict(gridcolor="#25364e"),
        hovermode="x unified",
        xaxis_rangeslider_visible=False,
        margin=dict(l=20, r=20, t=40, b=20),
        legend=dict(
            orientation="h",
            y=1.08,
            x=0
        )
    )

    price_fig.update_traces(
        increasing_line_color="#2dd4bf",
        decreasing_line_color="#fb7185",
        selector=dict(type="candlestick")
    )

    st.plotly_chart(
        price_fig,
        use_container_width=True
    )

    # =====================================================
    # RSI AND DAILY RETURN CHARTS
    # =====================================================

    col_left, col_right = st.columns(2)

    with col_left:

        st.subheader("📊 RSI Momentum")

        rsi_fig = go.Figure()

        rsi_fig.add_trace(
            go.Scatter(
                x=df["timestamp"],
                y=df["RSI"],
                mode="lines",
                name="RSI"
            )
        )

        rsi_fig.add_hline(
            y=70,
            line_dash="dash",
            annotation_text="70"
        )

        rsi_fig.add_hline(
            y=30,
            line_dash="dash",
            annotation_text="30"
        )

        rsi_fig.update_layout(
            height=320,
            yaxis=dict(range=[0, 100]),
            xaxis_title="Date",
            yaxis_title="RSI",
            hovermode="x unified",
            margin=dict(l=20, r=20, t=20, b=20)
        )

        st.plotly_chart(
            rsi_fig,
            use_container_width=True
        )

    with col_right:

        st.subheader("📈 Daily Return")

        return_fig = go.Figure()

        return_fig.add_trace(
            go.Bar(
                x=df["timestamp"],
                y=df["Daily_Return"],
                name="Daily Return"
            )
        )

        return_fig.add_hline(
            y=0,
            line_dash="dash"
        )

        return_fig.update_layout(
            height=320,
            xaxis_title="Date",
            yaxis_title="Return (%)",
            hovermode="x unified",
            margin=dict(l=20, r=20, t=20, b=20)
        )

        st.plotly_chart(
            return_fig,
            use_container_width=True
        )

    # =====================================================
    # MARKET ANALYSIS SUMMARY
    # =====================================================

    st.subheader("🧠 Market Analysis")

    a, b, c = st.columns(3)

    a.info(f"**RSI Status**\n\n{rsi_status}")

    b.info(f"**Trend**\n\n{trend}")

    c.info(f"**Daily Return**\n\n{change_label}")

    # =====================================================
    # RECENT MARKET DATA
    # =====================================================

    st.subheader("📋 Recent Market Data")

    display_columns = [
        "timestamp",
        "Open",
        "High",
        "Low",
        "Close",
        "Volume",
        "SMA",
        "EMA",
        "RSI",
        "Daily_Return",
        "Volatility"
    ]

    
    display_df = df[
        display_columns
    ].tail(10).copy()

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        label="📥 Download Market Report",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=f"{symbol}_market_report.csv",
        mime="text/csv",
        use_container_width=True
    )



# =========================================================
# AUTHENTICATED API REQUESTS
# =========================================================

def api_request(method, path, **kwargs):

    response = requests.request(
        method,
        API_URL + path,
        headers=get_headers(),
        timeout=10,
        **kwargs
    )

    if response.status_code in (401, 403):

        st.session_state.clear()

        st.rerun()

    response.raise_for_status()

    return response.json()


# =========================================================
# CURRENCY FORMATTING
# =========================================================

def money(value):

    return (
        "N/A"
        if value is None
        else f"₹{float(value):,.2f}"
    )


# =========================================================
# PORTFOLIO FORM FIELDS
# =========================================================

def stock_fields(prefix, record=None):

    record = record or {}

    a, b, c = st.columns(3)

    symbol = a.text_input(
        "Stock Symbol",
        value=record.get("symbol", "TMPV.NS"),
        max_chars=20,
        key=prefix + "_symbol"
    ).strip().upper()

    quantity = b.number_input(
        "Quantity",
        min_value=0.0001,
        value=float(record.get("quantity", 1)),
        step=0.0001,
        format="%.4f",
        key=prefix + "_qty"
    )

    price = c.number_input(
        "Buy Price",
        min_value=0.0001,
        value=float(record.get("buy_price", 320)),
        step=0.0001,
        format="%.4f",
        key=prefix + "_price"
    )

    return {
        "symbol": symbol,
        "quantity": f"{quantity:.4f}",
        "buy_price": f"{price:.4f}"
    }


# =========================================================
# PORTFOLIO PAGE
# =========================================================

def portfolio_page():

    st.subheader("💼 My Portfolio")

    st.caption(
        "Educational portfolio records only. "
        "No actual trades are executed. "
        "Values use latest stored closing prices. "
        "Amounts are displayed in INR, "
        "so use INR-denominated holdings."
    )

    message = st.session_state.pop(
        "portfolio_message",
        None
    )

    if message:

        st.success(message)

    # =====================================================
    # ADD STOCK
    # =====================================================

    with st.expander("➕ Add Stock to Portfolio"):

        with st.form(
            "portfolio_add",
            clear_on_submit=True
        ):

            payload = stock_fields("add")

            submitted = st.form_submit_button(
                "Add to Portfolio"
            )

        if submitted:

            if not payload["symbol"]:

                st.error("Enter a stock symbol.")

            else:

                try:

                    api_request(
                        "POST",
                        "/portfolio",
                        json=payload
                    )

                    st.session_state.portfolio_message = (
                        "Stock record added successfully."
                    )

                    st.rerun()

                except requests.RequestException as exc:

                    st.error(
                        f"Unable to add stock: {exc}"
                    )

    # =====================================================
    # FETCH USER PORTFOLIO
    # =====================================================

    try:

        records = api_request(
            "GET",
            "/portfolio"
        )["data"]

    except (
        requests.RequestException,
        KeyError,
        ValueError
    ) as exc:

        st.error(
            f"Unable to load holdings: {exc}"
        )

        return

    if not records:

        st.info(
            "Your portfolio is empty. "
            "Add a sample holding above."
        )

        return

    # =====================================================
    # PORTFOLIO PERFORMANCE
    # =====================================================

    try:

        performance = api_request(
            "GET",
            "/portfolio/performance"
        )

        holdings = performance["holdings"]

        complete = performance["valuation_complete"]

        priced = performance["priced_investment"]

        a, b, c, d = st.columns(4)

        a.metric(
            "Recorded Investment",
            money(performance["total_investment"])
        )

        b.metric(
            "Market Value"
            if complete
            else "Priced Holdings Value",
            money(performance["total_market_value"])
            if priced
            else "N/A"
        )

        c.metric(
            "Unrealized P&L"
            if complete
            else "Priced Holdings P&L",
            money(performance["total_profit_loss"])
            if priced
            else "N/A"
        )

        d.metric(
            "Return"
            if complete
            else "Priced Holdings Return",
            f"{performance['total_return_percentage']:+.2f}%"
            if priced
            else "N/A"
        )

        if not complete:

            st.warning(
                f"{performance['missing_prices']} "
                "holding(s) lack stored prices. "
                "Valuation and returns cover "
                "only priced holdings."
            )

        # =================================================
        # HOLDINGS TABLE
        # =================================================

        df = pd.DataFrame(holdings)

        st.download_button(
            label="📥 Download Portfolio Report",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="portfolio_report.csv",
            mime="text/csv",
            use_container_width=True
        )

        if not df.empty:

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            valid = df.dropna(
                subset=["market_value"]
            ).copy()

            valid["market_value"] = pd.to_numeric(
                valid["market_value"],
                errors="coerce"
            )

            valid = valid[
                valid["market_value"] > 0
            ]

            # =============================================
            # PORTFOLIO ALLOCATION CHART
            # =============================================

            if not valid.empty:

                allocation = valid.groupby(
                    "symbol",
                    as_index=False
                )["market_value"].sum()

                fig = go.Figure(
                    go.Pie(
                        labels=allocation["symbol"],
                        values=allocation["market_value"],
                        hole=0.45
                    )
                )

                fig.update_layout(
                    title="Allocation of priced holdings"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

    except (
        requests.RequestException,
        KeyError,
        ValueError,
        TypeError
    ) as exc:

        st.warning(
            f"Performance unavailable: {exc}. "
            "You can still manage records below."
        )

    # =====================================================
    # MANAGE HOLDINGS
    # =====================================================

    st.subheader("Manage Holdings")

    lookup = {
        r["id"]: r
        for r in records
    }

    selected = st.selectbox(
        "Choose a record",
        list(lookup),
        format_func=lambda i:
        f"{lookup[i]['symbol']} — record #{i}"
    )

    record = lookup[selected]

    # =====================================================
    # UPDATE HOLDING
    # =====================================================

    with st.form(f"edit_{selected}"):

        payload = stock_fields(
            f"edit_{selected}",
            record
        )

        save = st.form_submit_button(
            "Update holding"
        )

    if save:

        if not payload["symbol"]:

            st.error("Enter a stock symbol.")

        else:

            try:

                api_request(
                    "PUT",
                    f"/portfolio/{selected}",
                    json=payload
                )

                st.session_state.portfolio_message = (
                    "Holding updated successfully."
                )

                st.rerun()

            except requests.RequestException as exc:

                st.error(
                    f"Unable to update holding: {exc}"
                )

    # =====================================================
    # DELETE HOLDING
    # =====================================================

    confirm = st.checkbox(
        "Confirm deletion of this selected record",
        key=f"confirm_{selected}"
    )

    if st.button(
        "Delete holding",
        disabled=not confirm,
        key=f"delete_{selected}"
    ):

        try:

            api_request(
                "DELETE",
                f"/portfolio/{selected}"
            )

            st.session_state.portfolio_message = (
                "Holding deleted successfully."
            )

            st.rerun()

        except requests.RequestException as exc:

            st.error(
                f"Unable to delete holding: {exc}"
            )



# =========================================================
# MULTIPLE STOCK COMPARISON
# =========================================================

def comparison_page():

    st.subheader("📊 Multiple Stock Comparison")

    st.caption(
        "Compare historical stock performance "
        "using stored market data."
    )

    selected_stocks = st.multiselect(
        "Select Stocks",
        ["TMPV.NS", "INFY.NS", "TCS.NS"],
        default=["TMPV.NS", "INFY.NS", "TCS.NS"]
    )

    period = st.selectbox(
        "Comparison Period",
        ["1mo", "3mo", "6mo", "1y"],
        index=2
    )

    if len(selected_stocks) < 2:

        st.warning("Please select at least two stocks.")
        return

    period_days = {
        "1mo": 31,
        "3mo": 93,
        "6mo": 186,
        "1y": 365
    }

    stock_series = []

    # FETCH HISTORICAL DATA

    for symbol in selected_stocks:

        try:

            response = requests.get(
                f"{API_URL}/stocks/{symbol}/history",
                timeout=10
            )

            response.raise_for_status()

            df = pd.DataFrame(response.json()["data"])

            if df.empty:

                st.warning(f"No data for {symbol}")
                continue

            df["timestamp"] = (
                pd.to_datetime(
                    df["timestamp"],
                    utc=True
                )
                .dt.tz_convert("Asia/Kolkata")
                .dt.normalize()
            )

            df["close_price"] = pd.to_numeric(
                df["close_price"],
                errors="coerce"
            )

            df = df.dropna(
                subset=["timestamp", "close_price"]
            )

            df = df[df["close_price"] > 0]

            df = (
                df.sort_values("timestamp")
                .drop_duplicates("timestamp", keep="last")
            )

            prices = df.set_index(
                "timestamp"
            )["close_price"]

            prices.name = symbol

            if not prices.empty:

                stock_series.append(prices)

        except Exception as e:

            st.error(f"Unable to load {symbol}: {e}")

    if len(stock_series) != len(selected_stocks):

        st.warning(
            "Historical data is required "
            "for every selected stock."
        )
        return

    # ALIGN COMMON TRADING DATES

    comparison = pd.concat(
        stock_series,
        axis=1,
        join="inner"
    ).sort_index().dropna()

    if comparison.empty:

        st.warning("No common trading dates found.")
        return

    latest_date = comparison.index.max()

    start_date = latest_date - pd.Timedelta(
        days=period_days[period]
    )

    comparison = comparison.loc[
        comparison.index >= start_date
    ]

    if len(comparison) < 2:

        st.warning("Insufficient historical data.")
        return

    st.caption(
        f"Available comparison period: "
        f"{comparison.index.min().date()} to "
        f"{comparison.index.max().date()}"
    )

    # NORMALIZE STOCK PRICES

    normalized = (
        comparison / comparison.iloc[0]
    ) * 100

    # INTERACTIVE COMPARISON CHART

    fig = go.Figure()

    colors = [
        "#38bdf8",
        "#34d399",
        "#a78bfa"
    ]

    for i, symbol in enumerate(normalized.columns):

        fig.add_trace(
            go.Scatter(
                x=normalized.index,
                y=normalized[symbol],
                mode="lines",
                name=symbol,
                line=dict(
                    width=3,
                    color=colors[i % len(colors)]
                )
            )
        )

    fig.add_hline(
        y=100,
        line_dash="dash",
        line_color="#64748b"
    )

    fig.update_layout(
        title="Historical Stock Performance",
        template="plotly_dark",
        paper_bgcolor="#111e32",
        plot_bgcolor="#111e32",
        height=500,
        xaxis_title="Date",
        yaxis_title="Normalized Price (Base 100)",
        hovermode="x unified",
        xaxis=dict(gridcolor="#25364e"),
        yaxis=dict(gridcolor="#25364e"),
        legend=dict(orientation="h")
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # PERFORMANCE SUMMARY

    st.subheader("📈 Performance Summary")

    results = []

    for symbol in comparison.columns:

        prices = comparison[symbol]

        start_price = float(prices.iloc[0])

        end_price = float(prices.iloc[-1])

        total_return = (
            (end_price - start_price)
            / start_price
        ) * 100

        daily_returns = prices.pct_change().dropna()

        volatility = (
            daily_returns.std() * (252 ** 0.5) * 100
        )

        results.append({
            "Stock": symbol,
            "Starting Price": round(start_price, 2),
            "Latest Close": round(end_price, 2),
            "Return (%)": round(total_return, 2),
            "Annualized Volatility (%)": round(
                volatility, 2
            )
        })

    summary_df = pd.DataFrame(results)

    st.dataframe(
        summary_df,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Returns exclude dividends and trading costs. "
        "Volatility assumes 252 trading days per year."
    )

    # DOWNLOAD COMPARISON REPORT

    st.download_button(
        label="📥 Download Comparison Report",
        data=summary_df.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name="stock_comparison_report.csv",
        mime="text/csv",
        use_container_width=True
    )



# =========================================================
# PORTFOLIO RISK ANALYTICS
# =========================================================

def risk_page():

    st.subheader("🛡️ Portfolio Risk Analytics")

    st.caption(
        "Historical risk analysis of current holdings. "
        "This is not actual past account performance."
    )

    # FETCH PORTFOLIO

    try:

        records = api_request(
            "GET",
            "/portfolio"
        )["data"]

    except Exception as e:

        st.error(f"Unable to load portfolio: {e}")
        return

    if not records:

        st.info("Add holdings to your portfolio first.")
        return

    quantities = {}

    for record in records:

        symbol = record["symbol"]

        quantities[symbol] = (
            quantities.get(symbol, 0)
            + float(record["quantity"])
        )

    period = st.selectbox(
        "Risk Analysis Period",
        ["1mo", "3mo", "6mo"],
        index=2
    )

    period_days = {
        "1mo": 31,
        "3mo": 93,
        "6mo": 186
    }

    stock_series = []

    # FETCH HISTORICAL PRICES

    for symbol in quantities:

        try:

            response = requests.get(
                f"{API_URL}/stocks/{symbol}/history",
                timeout=10
            )

            response.raise_for_status()

            df = pd.DataFrame(
                response.json()["data"]
            )

            if df.empty:

                st.warning(f"No data for {symbol}")
                return

            df["timestamp"] = pd.to_datetime(
                df["timestamp"],
                utc=True,
                errors="coerce"
            ).dt.tz_convert(
                "Asia/Kolkata"
            ).dt.normalize()

            df["close_price"] = pd.to_numeric(
                df["close_price"],
                errors="coerce"
            )

            df = df.dropna(
                subset=["timestamp", "close_price"]
            )

            df = df[df["close_price"] > 0]

            df = df.sort_values(
                "timestamp"
            ).drop_duplicates(
                "timestamp",
                keep="last"
            )

            prices = df.set_index(
                "timestamp"
            )["close_price"]

            prices.name = symbol

            if prices.empty:

                st.warning(
                    f"No valid prices for {symbol}"
                )
                return

            stock_series.append(prices)

        except Exception as e:

            st.error(f"Unable to load {symbol}: {e}")
            return

    # ALIGN HISTORICAL DATA

    prices = pd.concat(
        stock_series,
        axis=1,
        join="inner"
    ).sort_index().dropna()

    if prices.empty:

        st.warning("No common historical data.")
        return

    start_date = (
        prices.index.max()
        - pd.Timedelta(days=period_days[period])
    )

    prices = prices.loc[
        prices.index >= start_date
    ]

    if len(prices) < 3:

        st.warning("Insufficient historical data.")
        return

    st.caption(
        f"Available period: "
        f"{prices.index.min().date()} to "
        f"{prices.index.max().date()}"
    )

    # CALCULATE PORTFOLIO VALUE

    portfolio_value = pd.Series(
        0.0,
        index=prices.index
    )

    for symbol, quantity in quantities.items():

        portfolio_value += (
            prices[symbol] * quantity
        )

    daily_returns = (
        portfolio_value.pct_change().dropna()
    )

    # ANNUALIZED VOLATILITY

    daily_std = daily_returns.std()

    volatility = (
        daily_std * (252 ** 0.5) * 100
    )

    # MAXIMUM DRAWDOWN

    running_max = portfolio_value.cummax()

    drawdown = (
        portfolio_value / running_max - 1
    ) * 100

    max_drawdown = drawdown.min()

    # SHARPE RATIO
    # Assumed annual risk-free rate: 0%

    sharpe_ratio = (
        daily_returns.mean()
        / daily_std
        * (252 ** 0.5)
        if daily_std > 0 else None
    )

    # HISTORICAL RETURN

    total_return = (
        portfolio_value.iloc[-1]
        / portfolio_value.iloc[0]
        - 1
    ) * 100

    # KPI CARDS

    a, b, c, d = st.columns(4)

    a.metric(
        "Annualized Volatility",
        f"{volatility:.2f}%"
    )

    b.metric(
        "Maximum Drawdown",
        f"{max_drawdown:.2f}%"
    )

    c.metric(
        "Sharpe Ratio",
        f"{sharpe_ratio:.2f}"
        if sharpe_ratio is not None
        else "N/A"
    )

    d.metric(
        "Historical Return",
        f"{total_return:+.2f}%"
    )

    st.caption(
        "Annualization assumes 252 trading days. "
        "Sharpe ratio assumes a 0% risk-free rate."
    )

    # PORTFOLIO PERFORMANCE CHART

    st.subheader("📈 Historical Portfolio Value")

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=portfolio_value.index,
            y=portfolio_value,
            mode="lines",
            fill="tozeroy",
            name="Portfolio Value",
            line=dict(
                color="#38bdf8",
                width=3
            )
        )
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111e32",
        plot_bgcolor="#111e32",
        height=400,
        yaxis_title="Portfolio Value (₹)",
        hovermode="x unified"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # DRAWDOWN CHART

    st.subheader("📉 Historical Drawdown")

    drawdown_fig = go.Figure()

    drawdown_fig.add_trace(
        go.Scatter(
            x=drawdown.index,
            y=drawdown,
            fill="tozeroy",
            name="Drawdown",
            line=dict(
                color="#fb7185",
                width=2
            )
        )
    )

    drawdown_fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111e32",
        plot_bgcolor="#111e32",
        height=350,
        yaxis_title="Drawdown (%)"
    )

    st.plotly_chart(
        drawdown_fig,
        use_container_width=True
    )

    # CORRELATION HEATMAP

    st.subheader("🔥 Stock Correlation Heatmap")

    if len(prices.columns) >= 2:

        correlation = prices.pct_change().corr()

        heatmap = go.Figure(
            go.Heatmap(
                z=correlation.values,
                x=correlation.columns,
                y=correlation.index,
                colorscale="RdBu",
                zmin=-1,
                zmax=1,
                text=correlation.round(2).values,
                texttemplate="%{text}"
            )
        )

        heatmap.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111e32",
            plot_bgcolor="#111e32",
            height=400
        )

        st.plotly_chart(
            heatmap,
            use_container_width=True
        )

    else:

        st.info(
            "Add at least two different stocks "
            "to view the correlation heatmap."
        )

    # DOWNLOAD RISK REPORT

    report = pd.DataFrame({
        "Portfolio Value": portfolio_value,
        "Drawdown (%)": drawdown,
        "Daily Return (%)": daily_returns * 100
    })

    report.index.name = "Date"

    st.download_button(
        label="📥 Download Risk Analysis Report",
        data=report.to_csv().encode("utf-8-sig"),
        file_name="portfolio_risk_report.csv",
        mime="text/csv",
        use_container_width=True
    )



# =========================================================
# PORTFOLIO RISK ANALYTICS
# =========================================================

def risk_page():

    st.subheader("🛡️ Portfolio Risk Analytics")

    st.caption(
        "Historical risk analysis of current holdings. "
        "This is not actual past account performance."
    )

    # FETCH PORTFOLIO

    try:

        records = api_request(
            "GET",
            "/portfolio"
        )["data"]

    except Exception as e:

        st.error(f"Unable to load portfolio: {e}")
        return

    if not records:

        st.info("Add holdings to your portfolio first.")
        return

    quantities = {}

    for record in records:

        symbol = record["symbol"]

        quantities[symbol] = (
            quantities.get(symbol, 0)
            + float(record["quantity"])
        )

    period = st.selectbox(
        "Risk Analysis Period",
        ["1mo", "3mo", "6mo"],
        index=2
    )

    period_days = {
        "1mo": 31,
        "3mo": 93,
        "6mo": 186
    }

    stock_series = []

    # FETCH HISTORICAL PRICES

    for symbol in quantities:

        try:

            response = requests.get(
                f"{API_URL}/stocks/{symbol}/history",
                timeout=10
            )

            response.raise_for_status()

            df = pd.DataFrame(
                response.json()["data"]
            )

            if df.empty:

                st.warning(f"No data for {symbol}")
                return

            df["timestamp"] = pd.to_datetime(
                df["timestamp"],
                utc=True,
                errors="coerce"
            ).dt.tz_convert(
                "Asia/Kolkata"
            ).dt.normalize()

            df["close_price"] = pd.to_numeric(
                df["close_price"],
                errors="coerce"
            )

            df = df.dropna(
                subset=["timestamp", "close_price"]
            )

            df = df[df["close_price"] > 0]

            df = df.sort_values(
                "timestamp"
            ).drop_duplicates(
                "timestamp",
                keep="last"
            )

            prices = df.set_index(
                "timestamp"
            )["close_price"]

            prices.name = symbol

            if prices.empty:

                st.warning(
                    f"No valid prices for {symbol}"
                )
                return

            stock_series.append(prices)

        except Exception as e:

            st.error(f"Unable to load {symbol}: {e}")
            return

    # ALIGN HISTORICAL DATA

    prices = pd.concat(
        stock_series,
        axis=1,
        join="inner"
    ).sort_index().dropna()

    if prices.empty:

        st.warning("No common historical data.")
        return

    start_date = (
        prices.index.max()
        - pd.Timedelta(days=period_days[period])
    )

    prices = prices.loc[
        prices.index >= start_date
    ]

    if len(prices) < 3:

        st.warning("Insufficient historical data.")
        return

    st.caption(
        f"Available period: "
        f"{prices.index.min().date()} to "
        f"{prices.index.max().date()}"
    )

    # CALCULATE PORTFOLIO VALUE

    portfolio_value = pd.Series(
        0.0,
        index=prices.index
    )

    for symbol, quantity in quantities.items():

        portfolio_value += (
            prices[symbol] * quantity
        )

    daily_returns = (
        portfolio_value.pct_change().dropna()
    )

    # ANNUALIZED VOLATILITY

    daily_std = daily_returns.std()

    volatility = (
        daily_std * (252 ** 0.5) * 100
    )

    # MAXIMUM DRAWDOWN

    running_max = portfolio_value.cummax()

    drawdown = (
        portfolio_value / running_max - 1
    ) * 100

    max_drawdown = drawdown.min()

    # SHARPE RATIO
    # Assumed annual risk-free rate: 0%

    sharpe_ratio = (
        daily_returns.mean()
        / daily_std
        * (252 ** 0.5)
        if daily_std > 0 else None
    )

    # HISTORICAL RETURN

    total_return = (
        portfolio_value.iloc[-1]
        / portfolio_value.iloc[0]
        - 1
    ) * 100

    # KPI CARDS

    a, b, c, d = st.columns(4)

    a.metric(
        "Annualized Volatility",
        f"{volatility:.2f}%"
    )

    b.metric(
        "Maximum Drawdown",
        f"{max_drawdown:.2f}%"
    )

    c.metric(
        "Sharpe Ratio",
        f"{sharpe_ratio:.2f}"
        if sharpe_ratio is not None
        else "N/A"
    )

    d.metric(
        "Historical Return",
        f"{total_return:+.2f}%"
    )

    st.caption(
        "Annualization assumes 252 trading days. "
        "Sharpe ratio assumes a 0% risk-free rate."
    )

    # PORTFOLIO PERFORMANCE CHART

    st.subheader("📈 Historical Portfolio Value")

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=portfolio_value.index,
            y=portfolio_value,
            mode="lines",
            fill="tozeroy",
            name="Portfolio Value",
            line=dict(
                color="#38bdf8",
                width=3
            )
        )
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111e32",
        plot_bgcolor="#111e32",
        height=400,
        yaxis_title="Portfolio Value (₹)",
        hovermode="x unified"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # DRAWDOWN CHART

    st.subheader("📉 Historical Drawdown")

    drawdown_fig = go.Figure()

    drawdown_fig.add_trace(
        go.Scatter(
            x=drawdown.index,
            y=drawdown,
            fill="tozeroy",
            name="Drawdown",
            line=dict(
                color="#fb7185",
                width=2
            )
        )
    )

    drawdown_fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111e32",
        plot_bgcolor="#111e32",
        height=350,
        yaxis_title="Drawdown (%)"
    )

    st.plotly_chart(
        drawdown_fig,
        use_container_width=True
    )

    # CORRELATION HEATMAP

    st.subheader("🔥 Stock Correlation Heatmap")

    if len(prices.columns) >= 2:

        correlation = prices.pct_change().corr()

        heatmap = go.Figure(
            go.Heatmap(
                z=correlation.values,
                x=correlation.columns,
                y=correlation.index,
                colorscale="RdBu",
                zmin=-1,
                zmax=1,
                text=correlation.round(2).values,
                texttemplate="%{text}"
            )
        )

        heatmap.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111e32",
            plot_bgcolor="#111e32",
            height=400
        )

        st.plotly_chart(
            heatmap,
            use_container_width=True
        )

    else:

        st.info(
            "Add at least two different stocks "
            "to view the correlation heatmap."
        )

    # DOWNLOAD RISK REPORT

    report = pd.DataFrame({
        "Portfolio Value": portfolio_value,
        "Drawdown (%)": drawdown,
        "Daily Return (%)": daily_returns * 100
    })

    report.index.name = "Date"

    st.download_button(
        label="📥 Download Risk Analysis Report",
        data=report.to_csv().encode("utf-8-sig"),
        file_name="portfolio_risk_report.csv",
        mime="text/csv",
        use_container_width=True
    )


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

page = st.sidebar.radio(
    "Navigation",
    [
        "Market Analytics",
        "My Portfolio",
        "Stock Comparison",
        "Risk Analytics"
    ]
)

if page == "Market Analytics":

    market_page()

elif page == "My Portfolio":

    portfolio_page()

elif page == "Stock Comparison":

    comparison_page()

else:

    risk_page()





# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "Financial Analytics Platform • "
    "Python • FastAPI • PostgreSQL • "
    "Pandas • Plotly • Streamlit"
)
