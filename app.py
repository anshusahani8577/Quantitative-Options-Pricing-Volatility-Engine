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
    initial_sidebar_state="collapsed"
)

# --- RESPONSIVE WHITE THEME & COLORFUL TYPOGRAPHY ---
st.markdown("""
<style>
    .stApp {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
    }
    .block-container {
        padding-top: 1.1rem !important;
        padding-bottom: 1.5rem !important;
        max-width: 1200px;
    }
    /* Crisp dark text on all labels and inputs */
    label, p, span, .stRadio label {
        color: #0F172A !important;
        font-weight: 600 !important;
    }
    /* Hero Banner */
    .hero-box {
        background: linear-gradient(135deg, #EFF6FF 0%, #F0FDF4 50%, #F5F3FF 100%);
        border: 1px solid #BFDBFE;
        border-radius: 14px;
        padding: 16px 20px;
        margin-bottom: 14px;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.05);
    }
    .hero-title {
        font-size: clamp(20px, 3vw, 28px);
        font-weight: 800;
        color: #1D4ED8 !important;
        line-height: 1.25;
        margin: 0;
    }
    .hero-sub {
        color: #334155 !important;
        font-size: clamp(12px, 1.5vw, 14px);
        margin-top: 4px;
        font-weight: 500 !important;
    }
    /* Responsive KPI Grid (6 cols on PC, 2 cols on Phone) */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(6, 1fr);
        gap: 10px;
        margin-bottom: 16px;
    }
    @media (max-width: 768px) {
        .kpi-grid {
            grid-template-columns: repeat(2, 1fr);
        }
    }
    .kpi-card {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 12px 10px;
        text-align: center;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }
    .kpi-label {
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        color: #475569 !important;
        margin-bottom: 4px;
    }
    .kpi-value {
        font-size: 20px;
        font-weight: 800;
    }
    .sec-header {
        font-size: 16px;
        font-weight: 700;
        color: #0F172A !important;
        margin: 12px 0 10px 0;
        border-left: 4px solid #2563EB;
        padding-left: 10px;
    }
</style>
""", unsafe_allow_html=True)

# --- SESSION STATE FOR WORKING PRESET BUTTONS ---
if "spot_val" not in st.session_state:
    st.session_state.spot_val = 500.0
if "strike_val" not in st.session_state:
    st.session_state.strike_val = 500.0

# --- HERO TITLE ---
st.markdown("""
<div class="hero-box">
    <div class="hero-title">📊 Quantitative Options Pricing & Volatility Engine</div>
    <div class="hero-sub">Black-Scholes-Merton Valuation • Analytical Greeks • Volatility Skew & Risk Premium</div>
</div>
""", unsafe_allow_html=True)

# --- MAIN SCREEN CONTRACT INPUTS (VISIBLE ON BOTH PHONE & PC) ---
st.markdown('<div class="sec-header">⚙️ Configure Option Contract</div>', unsafe_allow_html=True)

c1, c2, c3, c4, c5, c6 = st.columns([1.1, 1, 1, 1, 1, 1])

with c1:
    opt_type = st.radio("Option Type", ["Call", "Put"], horizontal=True).lower()

with c2:
    S = st.number_input("Spot Price ($)", min_value=1.0, key="spot_val", step=5.0)

with c3:
    K = st.number_input("Strike Price ($)", min_value=1.0, key="strike_val", step=5.0)

with c4:
    days = st.number_input("Expiry (Days)", min_value=1, max_value=730, value=30, step=1)

with c5:
    sigma = st.number_input("Volatility (%)", min_value=1.0, max_value=200.0, value=20.0, step=1.0) / 100.0

with c6:
    r = st.number_input("Risk-Free Rate (%)", min_value=0.0, max_value=15.0, value=4.5, step=0.25) / 100.0

# Quick Moneyness Buttons (Instant Strike Update)
b1, b2, b3, _ = st.columns([1, 1, 1, 5])
if b1.button("📉 OTM Strike", use_container_width=True):
    st.session_state.strike_val = round(S * 1.05 if opt_type == "call" else S * 0.95, 2)
    st.rerun()
if b2.button("🎯 ATM Strike", use_container_width=True):
    st.session_state.strike_val = round(S, 2)
    st.rerun()
if b3.button("📈 ITM Strike", use_container_width=True):
    st.session_state.strike_val = round(S * 0.95 if opt_type == "call" else S * 1.05, 2)
    st.rerun()

# --- COMPUTE PRICE & GREEKS ---
T = days / 365.0
engine = BlackScholesEngine(S=S, K=K, T=T, r=r, sigma=sigma)
price = engine.price(opt_type)
greeks = engine.greeks(opt_type)

# --- SECTION 1: RESPONSIVE COLORFUL KPI CARDS ---
st.markdown(f'<div class="sec-header">1. {opt_type.upper()} Option Valuation & Risk Sensitivities (Greeks)</div>', unsafe_allow_html=True)

st.markdown(f"""
<div class="kpi-grid">
    <div class="kpi-card" style="border-top: 4px solid #059669;">
        <div class="kpi-label">Fair Value</div>
        <div class="kpi-value" style="color: #059669;">${price:.2f}</div>
    </div>
    <div class="kpi-card" style="border-top: 4px solid #2563EB;">
        <div class="kpi-label">Delta (Δ)</div>
        <div class="kpi-value" style="color: #2563EB;">{greeks['delta']:.4f}</div>
    </div>
    <div class="kpi-card" style="border-top: 4px solid #4F46E5;">
        <div class="kpi-label">Gamma (Γ)</div>
        <div class="kpi-value" style="color: #4F46E5;">{greeks['gamma']:.4f}</div>
    </div>
    <div class="kpi-card" style="border-top: 4px solid #E11D48;">
        <div class="kpi-label">Theta (Θ/day)</div>
        <div class="kpi-value" style="color: #E11D48;">{greeks['theta']:.4f}</div>
    </div>
    <div class="kpi-card" style="border-top: 4px solid #D97706;">
        <div class="kpi-label">Vega (ν/1%)</div>
        <div class="kpi-value" style="color: #D97706;">{greeks['vega']:.4f}</div>
    </div>
    <div class="kpi-card" style="border-top: 4px solid #7C3AED;">
        <div class="kpi-label">Rho (ρ/1%)</div>
        <div class="kpi-value" style="color: #7C3AED;">{greeks['rho']:.4f}</div>
    </div>
</div>
""", unsafe_allow_html=True)

# --- SECTION 2: RESPONSIVE CHARTS ---
col_left, col_right = st.columns(2)

spot_range = np.linspace(S * 0.75, S * 1.25, 80)
bs_prices = [BlackScholesEngine(s, K, T, r, sigma).price(opt_type) for s in spot_range]
deltas = [BlackScholesEngine(s, K, T, r, sigma).greeks(opt_type)["delta"] for s in spot_range]
gammas = [BlackScholesEngine(s, K, T, r, sigma).greeks(opt_type)["gamma"] for s in spot_range]
intrinsic = [max(0.0, s - K) if opt_type == "call" else max(0.0, K - s) for s in spot_range]

with col_left:
    st.markdown('<div class="sec-header">2. Option Payoff & Greeks Sensitivity</div>', unsafe_allow_html=True)
    tab1, tab2 = st.tabs(["Valuation vs. Payoff", "Delta & Gamma"])

    with tab1:
        fig_payoff = go.Figure()
        fig_payoff.add_trace(go.Scatter(x=spot_range, y=bs_prices, mode="lines", name="BS Fair Value", line=dict(color="#059669", width=3)))
        fig_payoff.add_trace(go.Scatter(x=spot_range, y=intrinsic, mode="lines", name="Expiry Payoff", line=dict(color="#2563EB", width=2, dash="dash")))
        fig_payoff.add_vline(x=S, line_dash="dot", line_color="#D97706")
        fig_payoff.update_layout(
            paper_bgcolor="#FFFFFF", plot_bgcolor="#F8FAFC", font=dict(color="#0F172A", size=11),
            xaxis=dict(title="Spot Price ($)", gridcolor="#E2E8F0"),
            yaxis=dict(title="Option Value ($)", gridcolor="#E2E8F0"),
            height=290, margin=dict(l=10, r=10, t=25, b=10),
            legend=dict(orientation="h", y=1.12, x=0)
        )
        st.plotly_chart(fig_payoff, use_container_width=True)

    with tab2:
        fig_greeks = go.Figure()
        fig_greeks.add_trace(go.Scatter(x=spot_range, y=deltas, mode="lines", name="Delta (Δ)", line=dict(color="#2563EB", width=3)))
        fig_greeks.add_trace(go.Scatter(x=spot_range, y=gammas, mode="lines", name="Gamma (Γ)", yaxis="y2", line=dict(color="#E11D48", width=3)))
        fig_greeks.add_vline(x=S, line_dash="dot", line_color="#D97706")
        fig_greeks.update_layout(
            paper_bgcolor="#FFFFFF", plot_bgcolor="#F8FAFC", font=dict(color="#0F172A", size=11),
            xaxis=dict(title="Spot Price ($)", gridcolor="#E2E8F0"),
            yaxis=dict(title="Delta", color="#2563EB", gridcolor="#E2E8F0"),
            yaxis2=dict(title="Gamma", overlaying="y", side="right", color="#E11D48"),
            height=290, margin=dict(l=10, r=10, t=25, b=10),
            legend=dict(orientation="h", y=1.12, x=0)
        )
        st.plotly_chart(fig_greeks, use_container_width=True)

with col_right:
    st.markdown('<div class="sec-header">3. Implied Volatility Skew & Risk Premium</div>', unsafe_allow_html=True)
    c_in1, c_in2 = st.columns([1.3, 1])
    ticker_symbol = c_in1.text_input("Ticker (SPY, QQQ, NVDA):", value="SPY").upper()

   with col_right:
    st.markdown('<div class="sec-header">3. Implied Volatility Skew & Risk Premium</div>', unsafe_allow_html=True)
    c_in1, c_in2 = st.columns([1.3, 1])
    ticker_symbol = c_in1.text_input("Ticker (SPY, QQQ, NVDA):", value="SPY").upper()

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
                chain = ticker.option_chain(selected_exp)
                opt_df = chain.calls if opt_type == "call" else chain.puts
                filtered = opt_df[(opt_df["strike"] >= spot_price * 0.85) & (opt_df["strike"] <= spot_price * 1.15)].copy()
                if not filtered.empty:
                    live_loaded = True
                    strikes_plot = filtered["strike"]
                    iv_plot = filtered["impliedVolatility"] * 100
                    rv_plot = realized_vol
                    spot_plot = spot_price
                    caption_txt = f"🟢 Live {ticker_symbol} ({opt_type.upper()}) | Spot: ${spot_price:.2f} | 30D RV: {realized_vol:.1f}%"
        except Exception:
            live_loaded = False

    if not live_loaded:
        c_in2.selectbox("Expiration:", ["30D Benchmark"])
        spot_plot = S
        rv_plot = (sigma * 100) * 0.85
        strikes_plot = np.linspace(S * 0.85, S * 1.15, 25)
        moneyness = strikes_plot / S
        iv_plot = (sigma * 100) - 35 * (moneyness - 1.0) + 140 * ((moneyness - 1.0) ** 2)
        caption_txt = f"🔵 Calibrated Skew Model | Spot: ${S:.2f} | 30D RV: {rv_plot:.1f}%"

    fig_iv = go.Figure()
    fig_iv.add_trace(go.Scatter(
        x=strikes_plot,
        y=iv_plot,
        mode="lines+markers",
        name="Implied Vol (%)",
        line=dict(color="#4F46E5", width=3),
        marker=dict(size=6, color="#2563EB"),
        fill="tozeroy",
        fillcolor="rgba(79, 70, 229, 0.10)"
    ))
    fig_iv.add_hline(y=rv_plot, line_dash="dash", line_color="#059669", annotation_text=f"RV {rv_plot:.1f}%")
    fig_iv.add_vline(x=spot_plot, line_dash="dot", line_color="#D97706")
    fig_iv.update_layout(
        title=dict(text=caption_txt, font=dict(size=12, color="#1E293B")),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#F8FAFC",
        font=dict(color="#0F172A", size=11),
        xaxis=dict(title="Strike ($)", gridcolor="#E2E8F0"),
        yaxis=dict(title="Annualized Vol (%)", gridcolor="#E2E8F0"),
        height=290,
        margin=dict(l=10, r=10, t=35, b=10)
    )
    st.plotly_chart(fig_iv, use_container_width=True)
