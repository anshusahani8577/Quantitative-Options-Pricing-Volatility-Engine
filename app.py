import streamlit as st
import yfinance as yf
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from black_scholes import BlackScholesEngine

st.set_page_config(
    page_title="Quant Options & Volatility Engine",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- HIGH-CONTRAST DARK THEME & COMPACT SPACING ---
st.markdown("""
<style>
    /* Force crisp white/light text everywhere */
    .stApp, .stApp p, .stApp label, .stApp span, .stApp div {
        color: #F8FAFC !important;
    }
    .stApp {
        background-color: #0B0F19;
    }
    /* Remove huge top blank space */
    .block-container {
        padding-top: 1.2rem !important;
        padding-bottom: 1rem !important;
    }
    /* Sidebar dark background & crisp labels */
    section[data-testid="stSidebar"] {
        background-color: #111827 !important;
        border-right: 1px solid #1E293B;
    }
    section[data-testid="stSidebar"] label, section[data-testid="stSidebar"] p, section[data-testid="stSidebar"] span {
        color: #F1F5F9 !important;
    }
    /* Input boxes dark with white text */
    input, select, div[data-baseweb="select"] > div {
        background-color: #1E293B !important;
        color: #FFFFFF !important;
        border-color: #334155 !important;
    }
    /* Buttons */
    .stButton > button {
        background-color: #1E293B !important;
        color: #38BDF8 !important;
        border: 1px solid #38BDF8 !important;
        padding: 4px 10px !important;
    }
    /* Compact Hero Banner */
    .hero-box {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
        border: 1px solid #38BDF850;
        border-radius: 10px;
        padding: 12px 20px;
        margin-bottom: 12px;
    }
    .hero-title {
        font-size: 22px;
        font-weight: 800;
        color: #38BDF8 !important;
        margin: 0;
    }
    .hero-sub {
        color: #CBD5E1 !important;
        font-size: 13px;
        margin-top: 2px;
    }
    /* Compact KPI Cards */
    .kpi-card {
        background-color: #131B2E;
        border-radius: 8px;
        padding: 10px 8px;
        text-align: center;
        border-top: 3px solid #38BDF8;
    }
    .kpi-label {
        font-size: 11px;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        color: #CBD5E1 !important;
        margin-bottom: 4px;
    }
    .kpi-value {
        font-size: 20px;
        font-weight: 700;
    }
    /* Compact Section Headers */
    .sec-header {
        font-size: 16px;
        font-weight: 700;
        color: #F8FAFC !important;
        margin: 10px 0 8px 0;
        border-left: 4px solid #10B981;
        padding-left: 8px;
    }
</style>
""", unsafe_allow_html=True)

# --- COMPACT HERO HEADER ---
st.markdown("""
<div class="hero-box">
    <div class="hero-title">📊 Quantitative Options Pricing & Volatility Engine</div>
    <div class="hero-sub">Black-Scholes-Merton Valuation • Analytical Greeks • Volatility Skew & Term Structure</div>
</div>
""", unsafe_allow_html=True)

# --- SIDEBAR CONTROLS ---
st.sidebar.markdown("### ⚙️ Contract Parameters")
opt_type = st.sidebar.radio("Contract Type", ["call", "put"], horizontal=True)
S = st.sidebar.number_input("Spot Price ($)", min_value=1.0, value=500.0, step=5.0)
K = st.sidebar.number_input("Strike Price ($)", min_value=1.0, value=500.0, step=5.0)
days = st.sidebar.slider("Days to Expiration (DTE)", 1, 365, 30)
r = st.sidebar.slider("Risk-Free Rate (%)", 0.0, 10.0, 4.5, step=0.1) / 100.0
sigma = st.sidebar.slider("Implied Volatility (%)", 5.0, 150.0, 20.0, step=0.5) / 100.0

col_b1, col_b2, col_b3 = st.sidebar.columns(3)
if col_b1.button("OTM"):
    K = S * 1.05 if opt_type == "call" else S * 0.95
if col_b2.button("ATM"):
    K = S
if col_b3.button("ITM"):
    K = S * 0.95 if opt_type == "call" else S * 1.05

# --- CALCULATE PRICE & GREEKS ---
T = days / 365.0
engine = BlackScholesEngine(S=S, K=K, T=T, r=r, sigma=sigma)
price = engine.price(opt_type)
greeks = engine.greeks(opt_type)

# --- ROW 1: COMPACT COLORFUL KPI CARDS ---
st.markdown('<div class="sec-header">1. Analytical Valuation & Risk Sensitivities (Greeks)</div>', unsafe_allow_html=True)

kpis = [
    ("Fair Value", f"${price:.2f}", "#10B981"),
    ("Delta (Δ)", f"{greeks['delta']:.4f}", "#38BDF8"),
    ("Gamma (Γ)", f"{greeks['gamma']:.4f}", "#818CF8"),
    ("Theta (Θ/day)", f"{greeks['theta']:.4f}", "#F43F5E"),
    ("Vega (ν/1%)", f"{greeks['vega']:.4f}", "#F59E0B"),
    ("Rho (ρ/1%)", f"{greeks['rho']:.4f}", "#A78BFA"),
]

cols = st.columns(6)
for col, (label, val, accent) in zip(cols, kpis):
    col.markdown(f"""
    <div class="kpi-card" style="border-top-color: {accent};">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value" style="color: {accent} !important;">{val}</div>
    </div>
    """, unsafe_allow_html=True)

# --- ROW 2: SIDE-BY-SIDE COMPACT CHARTS (NO EXCESS SCROLLING) ---
col_left, col_right = st.columns(2)

spot_range = np.linspace(S * 0.75, S * 1.25, 80)
bs_prices = [BlackScholesEngine(s, K, T, r, sigma).price(opt_type) for s in spot_range]
deltas = [BlackScholesEngine(s, K, T, r, sigma).greeks(opt_type)["delta"] for s in spot_range]
gammas = [BlackScholesEngine(s, K, T, r, sigma).greeks(opt_type)["gamma"] for s in spot_range]
intrinsic = [max(0.0, s - K) if opt_type == "call" else max(0.0, K - s) for s in spot_range]

with col_left:
    st.markdown('<div class="sec-header">2. Option Payoff & Delta/Gamma Curves</div>', unsafe_allow_html=True)
    tab1, tab2 = st.tabs(["Valuation vs. Intrinsic", "Delta & Gamma Exposure"])

    with tab1:
        fig_payoff = go.Figure()
        fig_payoff.add_trace(go.Scatter(x=spot_range, y=bs_prices, mode="lines", name="BS Fair Value", line=dict(color="#10B981", width=3)))
        fig_payoff.add_trace(go.Scatter(x=spot_range, y=intrinsic, mode="lines", name="Expiry Payoff", line=dict(color="#38BDF8", width=2, dash="dash")))
        fig_payoff.add_vline(x=S, line_dash="dot", line_color="#F59E0B")
        fig_payoff.update_layout(
            paper_bgcolor="#131B2E", plot_bgcolor="#0B0F19", font=dict(color="#F8FAFC", size=11),
            xaxis_title="Spot Price ($)", yaxis_title="Value ($)",
            height=280, margin=dict(l=10, r=10, t=25, b=10),
            legend=dict(orientation="h", y=1.12, x=0)
        )
        st.plotly_chart(fig_payoff, use_container_width=True)

    with tab2:
        fig_greeks = go.Figure()
        fig_greeks.add_trace(go.Scatter(x=spot_range, y=deltas, mode="lines", name="Delta (Δ)", line=dict(color="#38BDF8", width=3)))
        fig_greeks.add_trace(go.Scatter(x=spot_range, y=gammas, mode="lines", name="Gamma (Γ)", yaxis="y2", line=dict(color="#F43F5E", width=3)))
        fig_greeks.add_vline(x=S, line_dash="dot", line_color="#F59E0B")
        fig_greeks.update_layout(
            paper_bgcolor="#131B2E", plot_bgcolor="#0B0F19", font=dict(color="#F8FAFC", size=11),
            xaxis_title="Spot Price ($)",
            yaxis=dict(title="Delta", color="#38BDF8"),
            yaxis2=dict(title="Gamma", overlaying="y", side="right", color="#F43F5E"),
            height=280, margin=dict(l=10, r=10, t=25, b=10),
            legend=dict(orientation="h", y=1.12, x=0)
        )
        st.plotly_chart(fig_greeks, use_container_width=True)

with col_right:
    st.markdown('<div class="sec-header">3. Implied Volatility Skew & Risk Premium</div>', unsafe_allow_html=True)
    c_in1, c_in2 = st.columns([1.3, 1])
    ticker_symbol = c_in1.text_input("Ticker (e.g., SPY, QQQ, NVDA):", value="SPY").upper()

    live_loaded = False
    if ticker_symbol:
        try:
            ticker = yf.Ticker(ticker_symbol)
            expirations = ticker.options
            if expirations and len(expirations) > 0:
                selected_exp = c_in2.selectbox("Expiration:", expirations[:6])
                spot_price = ticker.history(period="1d")["Close"].iloc[-1]
                hist = ticker.history(period="3mo")
                hist["Log_Ret"] = np.log(hist["Close"] / hist["Close"].shift(1))
                realized_vol = hist["Log_Ret"].std() * np.sqrt(252) * 100
                calls = ticker.option_chain(selected_exp).calls
                filtered = calls[(calls["strike"] >= spot_price * 0.85) & (calls["strike"] <= spot_price * 1.15)].copy()
                if not filtered.empty:
                    live_loaded = True
                    strikes_plot = filtered["strike"]
                    iv_plot = filtered["impliedVolatility"] * 100
                    rv_plot = realized_vol
                    spot_plot = spot_price
                    caption_txt = f"🟢 Live {ticker_symbol} | Spot: ${spot_price:.2f} | 30D RV: {realized_vol:.1f}%"
        except Exception:
            live_loaded = False

    if not live_loaded:
        c_in2.selectbox("Expiration:", ["30D Benchmark"])
        spot_plot = S
        rv_plot = (sigma * 100) * 0.85
        strikes_plot = np.linspace(S * 0.85, S * 1.15, 25)
        moneyness = strikes_plot / S
        iv_plot = (sigma * 100) - 35 * (moneyness - 1.0) + 140 * ((moneyness - 1.0) ** 2)
        caption_txt = f"🔵 Calibrated Equity Skew Model | Spot: ${S:.2f} | 30D RV: {rv_plot:.1f}%"

        fig_iv = go.Figure()
    fig_iv.add_trace(go.Scatter(
        x=strikes_plot,
        y=iv_plot,
        mode="lines+markers",
        name="Implied Vol (%)",
        line=dict(color="#818CF8", width=3),
        marker=dict(size=6, color="#38BDF8"),
        fill="tozeroy",
        fillcolor="rgba(129, 140, 248, 0.15)"
    ))
    fig_iv.add_hline(y=rv_plot, line_dash="dash", line_color="#10B981", annotation_text=f"RV {rv_plot:.1f}%")
    fig_iv.add_vline(x=spot_plot, line_dash="dot", line_color="#F59E0B")
    fig_iv.update_layout(
        title=dict(text=caption_txt, font=dict(size=12, color="#CBD5E1")),
        paper_bgcolor="#131B2E",
        plot_bgcolor="#0B0F19",
        font=dict(color="#F8FAFC", size=11),
        xaxis_title="Strike ($)",
        yaxis_title="Annualized Vol (%)",
        height=280,
        margin=dict(l=10, r=10, t=32, b=10)
    )
    st.plotly_chart(fig_iv, use_container_width=True)
