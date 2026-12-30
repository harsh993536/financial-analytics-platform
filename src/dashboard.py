import os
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
    page_title="FinAnalytics — Financial Analytics Platform",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="auto"
)

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")


# =========================================================
# PREMIUM FINTECH UI & DESIGN SYSTEM
# =========================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

:root {
    --bg-navy: #060b16;
    --bg-surface: #0b1324;
    --bg-card: rgba(15, 26, 46, 0.72);
    --border-subtle: rgba(56, 189, 248, 0.16);
    --border-glow: rgba(56, 189, 248, 0.45);
    --electric-blue: #2563eb;
    --cyan-accent: #06b6d4;
    --sky-glow: #38bdf8;
    --text-primary: #f1f5f9;
    --text-secondary: #94a3b8;
}

/* Animated gradient background + subtle glowing particles */
.stApp {
    background:
        radial-gradient(circle at 15% 20%, rgba(37, 99, 235, 0.16) 0%, transparent 40%),
        radial-gradient(circle at 85% 15%, rgba(6, 182, 212, 0.14) 0%, transparent 42%),
        radial-gradient(circle at 50% 85%, rgba(56, 189, 248, 0.08) 0%, transparent 50%),
        linear-gradient(135deg, #050914 0%, #0a1224 50%, #070d1a 100%);
    background-size: 200% 200%;
    animation: gradientShift 18s ease infinite;
    color: var(--text-primary);
    font-family: 'Inter', sans-serif;
}

.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    background-image:
        radial-gradient(rgba(56, 189, 248, 0.18) 1px, transparent 1px),
        radial-gradient(rgba(37, 99, 235, 0.14) 1px, transparent 1px);
    background-size: 64px 64px, 96px 96px;
    background-position: 0 0, 32px 32px;
    opacity: 0.35;
    pointer-events: none;
    z-index: 0;
    animation: particleFloat 24s linear infinite;
}

@keyframes gradientShift {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

@keyframes particleFloat {
    0% { transform: translateY(0px); }
    50% { transform: translateY(-14px); }
    100% { transform: translateY(0px); }
}

.block-container {
    max-width: 1480px;
    padding: 1.5rem 2.25rem 3rem;
    position: relative;
    z-index: 1;
}

[data-testid="stHeader"] {
    background: transparent;
}

h1, h2, h3 {
    font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
    color: var(--text-primary) !important;
    font-weight: 700 !important;
}

h1 {
    font-size: 2.5rem !important;
    font-weight: 800 !important;
    letter-spacing: -0.03em;
}

/* FinAnalytics Top Navbar */
.fa-navbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.85rem 1.4rem;
    background: rgba(11, 19, 36, 0.78);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid var(--border-subtle);
    border-radius: 16px;
    margin-bottom: 1.5rem;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
}

.fa-brand {
    display: flex;
    align-items: center;
    gap: 0.65rem;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.25rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: #f8fafc;
}

.fa-brand-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 34px;
    height: 34px;
    border-radius: 10px;
    background: linear-gradient(135deg, #2563eb, #06b6d4);
    color: white;
    font-weight: 800;
    font-size: 1rem;
    box-shadow: 0 0 18px rgba(6, 182, 212, 0.4);
}

.fa-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.35rem 0.9rem;
    border-radius: 999px;
    background: rgba(37, 99, 235, 0.16);
    border: 1px solid rgba(56, 189, 248, 0.32);
    color: #7dd3fc;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.03em;
    transition: border-color 0.2s ease, background 0.2s ease, transform 0.2s ease;
}

.fa-pill:hover {
    background: rgba(37, 99, 235, 0.24);
    border-color: rgba(56, 189, 248, 0.6);
    transform: translateY(-1px);
}

.fa-hero-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: clamp(2.2rem, 4.2vw, 3.5rem);
    font-weight: 800;
    line-height: 1.1;
    letter-spacing: -0.035em;
    margin: 1rem 0 1.15rem;
    background: linear-gradient(135deg, #ffffff 0%, #bae6fd 55%, #38bdf8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.fa-hero-sub {
    color: #94a3b8;
    font-size: 1.06rem;
    line-height: 1.7;
    max-width: 560px;
    margin-bottom: 1.75rem;
}

/* Glassmorphism Feature & Auth Cards */
.fa-glass-card {
    background: var(--bg-card);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid var(--border-subtle);
    border-radius: 18px;
    padding: 1.5rem;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.28);
    transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
    height: 100%;
}

.fa-glass-card:hover {
    transform: translateY(-5px);
    border-color: var(--border-glow);
    box-shadow: 0 14px 36px rgba(6, 182, 212, 0.18);
}

.fa-icon-box {
    width: 42px;
    height: 42px;
    border-radius: 12px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, rgba(37, 99, 235, 0.25), rgba(6, 182, 212, 0.2));
    border: 1px solid rgba(56, 189, 248, 0.3);
    color: #38bdf8;
    font-size: 1.25rem;
    margin-bottom: 0.85rem;
}

.fa-card-title {
    font-size: 1.08rem;
    font-weight: 700;
    color: #f1f5f9;
    margin-bottom: 0.4rem;
}

.fa-card-desc {
    font-size: 0.9rem;
    color: #94a3b8;
    line-height: 1.55;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0b1426 0%, #060b16 100%);
    border-right: 1px solid rgba(56, 189, 248, 0.14);
}

[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #38bdf8 !important;
}

/* KPI Metric Cards */
[data-testid="stMetric"] {
    background: linear-gradient(135deg, rgba(23, 42, 66, 0.85), rgba(13, 24, 42, 0.92));
    backdrop-filter: blur(12px);
    border: 1px solid rgba(56, 189, 248, 0.2);
    border-radius: 18px;
    padding: 22px;
    min-height: 150px;
    box-shadow: 0 8px 25px rgba(0, 0, 0, 0.25);
    transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-5px);
    border-color: #38bdf8;
    box-shadow: 0 10px 30px rgba(56, 189, 248, 0.18);
}

[data-testid="stMetricValue"] {
    color: #f1f5f9 !important;
    font-size: 28px !important;
    font-weight: 700;
}

[data-testid="stMetricLabel"] p {
    color: #94a3b8 !important;
    font-size: 13.5px;
}

/* Chart containers */
[data-testid="stPlotlyChart"] {
    background: rgba(13, 24, 42, 0.85);
    border: 1px solid rgba(56, 189, 248, 0.18);
    border-radius: 18px;
    padding: 16px;
    margin-bottom: 20px;
    box-shadow: 0 8px 25px rgba(0, 0, 0, 0.18);
}

/* Modern Buttons */
.stButton button,
.stFormSubmitButton button,
.stDownloadButton button {
    background: linear-gradient(135deg, #2563eb, #0891b2);
    color: #ffffff;
    border: 1px solid rgba(125, 211, 252, 0.25);
    border-radius: 12px;
    font-weight: 600;
    padding: 0.6rem 1.2rem;
    transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}

.stButton button:hover,
.stFormSubmitButton button:hover,
.stDownloadButton button:hover {
    transform: translateY(-2px);
    color: #ffffff;
    border-color: #7dd3fc;
    box-shadow: 0 6px 22px rgba(37, 99, 235, 0.4);
}

/* Forms & Glass Auth Container */
[data-testid="stForm"] {
    background: rgba(15, 26, 46, 0.78);
    backdrop-filter: blur(16px);
    border: 1px solid rgba(56, 189, 248, 0.24);
    border-radius: 18px;
    padding: 24px;
    box-shadow: 0 12px 36px rgba(0, 0, 0, 0.35);
}

[data-testid="stDataFrame"] {
    border: 1px solid rgba(56, 189, 248, 0.2);
    border-radius: 14px;
    overflow: hidden;
}

[data-testid="stExpander"] {
    background: rgba(13, 24, 42, 0.85);
    border-radius: 14px;
}

hr {
    border-color: rgba(56, 189, 248, 0.14) !important;
}

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

[data-testid="stMetric"],
[data-testid="stPlotlyChart"],
.fa-glass-card {
    animation: fadeIn 0.45s ease-out;
}

/* Tablet & Mobile Responsive Layouts */
@media (max-width: 1024px) {
    .block-container {
        padding: 1.25rem 1.25rem 2.5rem;
    }
}

@media (max-width: 768px) {
    .block-container {
        padding: 0.9rem 0.85rem 2rem;
    }
    h1 {
        font-size: 1.85rem !important;
    }
    .fa-hero-title {
        font-size: 2rem;
        margin: 0.75rem 0 0.85rem;
    }
    .fa-hero-sub {
        font-size: 0.96rem;
        margin-bottom: 1.25rem;
    }
    .fa-glass-card {
        padding: 1.15rem;
    }
    .fa-navbar {
        flex-direction: column;
        gap: 0.6rem;
        align-items: flex-start;
    }
    [data-testid="stMetric"] {
        padding: 14px;
        min-height: 115px;
    }
    [data-testid="stPlotlyChart"] {
        padding: 10px;
    }
}

/* Respect Reduced Motion Accessibility Preferences */
@media (prefers-reduced-motion: reduce) {
    .stApp,
    .stApp::before,
    [data-testid="stMetric"],
    [data-testid="stPlotlyChart"],
    .fa-glass-card,
    .stButton button,
    .stFormSubmitButton button,
    .stDownloadButton button {
        animation: none !important;
        transition: none !important;
    }
    [data-testid="stMetric"]:hover,
    .fa-glass-card:hover,
    .stButton button:hover,
    .stFormSubmitButton button:hover {
        transform: none !important;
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

if "auth_view" not in st.session_state:
    st.session_state.auth_view = "landing"


# =========================================================
# AUTHENTICATION HEADERS
# =========================================================

def get_headers():

    return {
        "Authorization":
        f"Bearer {st.session_state.access_token}"
    }


# =========================================================
# LANDING PAGE & SPLIT-SCREEN AUTHENTICATION
# =========================================================

def render_top_navbar():
    nav_left, nav_right = st.columns([3, 2], vertical_alignment="center")
    with nav_left:
        st.markdown("""
        <div class="fa-brand">
            <span class="fa-brand-badge">FA</span>
            <span>FinAnalytics</span>
            <span class="fa-pill">Financial Intelligence</span>
        </div>
        """, unsafe_allow_html=True)
    with nav_right:
        b1, b2, b3 = st.columns(3)
        with b1:
            if st.button("Overview", key="nav_overview", width="stretch"):
                st.session_state.auth_view = "landing"
                st.rerun()
        with b2:
            if st.button("Sign In", key="nav_signin", width="stretch"):
                st.session_state.auth_view = "login"
                st.rerun()
        with b3:
            if st.button("Get Started", key="nav_getstarted", width="stretch"):
                st.session_state.auth_view = "register"
                st.rerun()


def landing_page():
    render_top_navbar()

    hero_left, hero_right = st.columns([1.15, 1], gap="large", vertical_alignment="center")

    with hero_left:
        st.markdown("""
        <div class="fa-pill">Market &amp; Portfolio Analytics</div>
        <div class="fa-hero-title">Analyze Markets. Simulate Portfolios. Quantify Risk.</div>
        <div class="fa-hero-sub">
            FinAnalytics brings together historical market analytics, technical indicators
            (SMA, EMA, RSI), simulated portfolio tracking, and quantitative risk metrics
            in one unified dark-mode workspace.
        </div>
        """, unsafe_allow_html=True)

        cta1, cta2, _ = st.columns([1, 1, 1.2])
        with cta1:
            if st.button("Create Free Account", key="hero_register", width="stretch"):
                st.session_state.auth_view = "register"
                st.rerun()
        with cta2:
            if st.button("Sign In", key="hero_login", width="stretch"):
                st.session_state.auth_view = "login"
                st.rerun()

    with hero_right:
        # Interactive, animated financial chart using clearly labelled illustrative data
        days = [f"Day {i}" for i in range(1, 21)]
        portfolio_idx = [100.0, 102.4, 101.2, 104.5, 107.1, 106.3, 109.8, 112.4, 111.6, 115.2,
                         118.5, 117.4, 121.0, 124.6, 123.8, 127.5, 130.2, 129.1, 134.4, 138.0]
        sma_vals = [100.0, 101.2, 101.2, 102.0, 103.0, 104.3, 105.8, 108.0, 109.4, 111.1,
                    113.5, 115.0, 116.7, 119.3, 121.1, 122.9, 125.4, 127.0, 129.0, 131.8]

        frames = [
            go.Frame(
                data=[
                    go.Scatter(x=days[:k], y=portfolio_idx[:k]),
                    go.Scatter(x=days[:k], y=sma_vals[:k]),
                ],
                name=f"frame_{k}"
            )
            for k in range(2, len(days) + 1)
        ]

        demo_fig = go.Figure(
            data=[
                go.Scatter(
                    x=days,
                    y=portfolio_idx,
                    mode="lines+markers",
                    name="Illustrative Portfolio Index",
                    line=dict(color="#38bdf8", width=3, shape="spline"),
                    marker=dict(size=5, color="#7dd3fc"),
                    fill="tozeroy",
                    fillcolor="rgba(56, 189, 248, 0.14)",
                    hovertemplate="%{x}<br>Index: %{y:.1f}<extra></extra>"
                ),
                go.Scatter(
                    x=days,
                    y=sma_vals,
                    mode="lines",
                    name="Illustrative SMA (5)",
                    line=dict(color="#2563eb", width=2, dash="dot", shape="spline"),
                    hovertemplate="%{x}<br>SMA(5): %{y:.1f}<extra></extra>"
                ),
            ],
            frames=frames
        )

        demo_fig.update_layout(
            title=dict(
                text="Illustrative Market & Portfolio Trend (Sample Data)",
                font=dict(size=14, color="#e2e8f0")
            ),
            height=360,
            template="plotly_dark",
            paper_bgcolor="rgba(11, 19, 36, 0.85)",
            plot_bgcolor="rgba(11, 19, 36, 0.0)",
            margin=dict(l=44, r=20, t=56, b=36),
            xaxis=dict(
                showgrid=False,
                tickfont=dict(size=10, color="#94a3b8"),
                nticks=6
            ),
            yaxis=dict(
                gridcolor="rgba(56, 189, 248, 0.12)",
                tickfont=dict(size=10, color="#94a3b8"),
                range=[96, 142]
            ),
            legend=dict(orientation="h", y=1.08, x=0, font=dict(size=11, color="#cbd5e1")),
            hovermode="x unified",
            updatemenus=[
                dict(
                    type="buttons",
                    showactive=False,
                    x=1.0,
                    y=1.16,
                    xanchor="right",
                    yanchor="top",
                    direction="left",
                    bgcolor="rgba(37, 99, 235, 0.25)",
                    bordercolor="rgba(56, 189, 248, 0.4)",
                    font=dict(color="#e2e8f0", size=11),
                    buttons=[
                        dict(
                            label="▶ Animate",
                            method="animate",
                            args=[None, dict(frame=dict(duration=90, redraw=False), fromcurrent=True, mode="immediate")]
                        ),
                        dict(
                            label="⏸ Pause",
                            method="animate",
                            args=[[None], dict(frame=dict(duration=0, redraw=False), mode="immediate")]
                        ),
                    ]
                )
            ]
        )
        st.plotly_chart(demo_fig, width="stretch")

    st.divider()

    st.subheader("Platform Capabilities")
    c1, c2, c3, c4 = st.columns(4, gap="medium")
    features = [
        ("📈", "Market Analytics", "Interactive candlestick charts with SMA 20, EMA 20, RSI momentum, and volatility tracking."),
        ("💼", "Simulated Portfolio", "Track holdings, buy prices, market values, unrealized P&L, and export CSV reports."),
        ("⚖️", "Stock Comparison", "Normalize and compare multi-stock performance side-by-side over custom timeframes."),
        ("🛡️", "Risk Analytics", "Evaluate portfolio drawdown, daily return distributions, Sharpe-style metrics, and correlation heatmaps.")
    ]
    for col, (icon, title, desc) in zip([c1, c2, c3, c4], features):
        with col:
            st.markdown(f"""
            <div class="fa-glass-card">
                <div class="fa-icon-box">{icon}</div>
                <div class="fa-card-title">{title}</div>
                <div class="fa-card-desc">{desc}</div>
            </div>
            """, unsafe_allow_html=True)


def login_page():
    render_top_navbar()

    left_col, right_col = st.columns([1.05, 1], gap="large", vertical_alignment="center")

    with left_col:
        st.markdown("""
        <div class="fa-pill">Secure JWT Authentication</div>
        <div class="fa-hero-title" style="font-size: 2.3rem;">Welcome to FinAnalytics</div>
        <div class="fa-hero-sub">
            Sign in to access your personalized market workspace, simulated portfolio,
            and quantitative risk engine backed by FastAPI and PostgreSQL.
        </div>
        <div class="fa-glass-card" style="margin-top: 1rem;">
            <div class="fa-card-title">Why FinAnalytics?</div>
            <div class="fa-card-desc">
                • Real-time technical indicators (SMA, EMA, RSI, Volatility)<br>
                • Persistent PostgreSQL portfolio &amp; transaction tracking<br>
                • Multi-stock normalization &amp; correlation heatmaps<br>
                • One-click CSV report exports
            </div>
        </div>
        """, unsafe_allow_html=True)

    with right_col:
        default_tab = 1 if st.session_state.auth_view == "register" else 0
        tab_labels = ["Sign In", "Create Account"]
        login_tab, register_tab = st.tabs(tab_labels)

        with login_tab:
            with st.form("login_form"):
                st.markdown("### Sign In to Your Account")
                email = st.text_input("Email", placeholder="you@example.com")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                submitted = st.form_submit_button("Sign In", width="stretch")

            if submitted:
                with st.spinner("Authenticating..."):
                    try:
                        response = requests.post(
                            f"{API_URL}/login",
                            json={"email": email, "password": password},
                            timeout=10
                        )
                        if response.status_code == 200:
                            result = response.json()
                            st.session_state.access_token = result["access_token"]
                            st.session_state.username = result["username"]
                            st.rerun()
                        else:
                            st.error("Invalid email or password.")
                    except requests.exceptions.RequestException:
                        st.error("Backend connection failed. Please ensure the API server is running.")

        with register_tab:
            with st.form("register_form"):
                st.markdown("### Create Your FinAnalytics Account")
                username = st.text_input("Username", placeholder="Choose a username")
                email = st.text_input("Email Address", placeholder="you@example.com")
                password = st.text_input("Create Password", type="password", placeholder="Create a strong password")
                submitted = st.form_submit_button("Create Account", width="stretch")

            if submitted:
                with st.spinner("Creating account..."):
                    try:
                        response = requests.post(
                            f"{API_URL}/register",
                            json={"username": username, "email": email, "password": password},
                            timeout=10
                        )
                        if response.status_code == 201:
                            st.success("Account created! You can now sign in.")
                        else:
                            st.error(response.json().get("detail", "Registration failed"))
                    except requests.exceptions.RequestException:
                        st.error("Backend connection failed. Please ensure the API server is running.")

        if default_tab == 1:
            st.caption("Tip: Switch to the **Create Account** tab above to register a new account.")


# =========================================================
# CHECK LOGIN
# =========================================================

if not st.session_state.access_token:
    if st.session_state.auth_view == "landing":
        landing_page()
    else:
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

st.sidebar.markdown("""
<div class="fa-brand" style="margin-bottom: 0.75rem;">
    <span class="fa-brand-badge">FA</span>
    <span>FinAnalytics</span>
</div>
""", unsafe_allow_html=True)

st.sidebar.success(
    f"Signed in as **{st.session_state.username}**"
)

if st.sidebar.button("Logout", icon=":material/logout:", width="stretch"):
    st.session_state.clear()
    st.rerun()


# =========================================================
# APPLICATION HEADER
# =========================================================

st.markdown("""
<div class="fa-navbar">
    <div class="fa-brand">
        <span class="fa-brand-badge">FA</span>
        <span>FinAnalytics Workspace</span>
        <span class="fa-pill">Live SaaS Dashboard</span>
    </div>
    <div style="color: #94a3b8; font-size: 0.85rem;">
        FastAPI • PostgreSQL • Pandas • Plotly
    </div>
</div>
""", unsafe_allow_html=True)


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
