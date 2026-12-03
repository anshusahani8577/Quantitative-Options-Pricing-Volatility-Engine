import streamlit as st
import yfinance as yf
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from src.black_scholes import BlackScholesEngine
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

import streamlit as st
import yfinance as yf
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from src.black_scholes import BlackScholesEngine


st.set_page_config(page_title="Quant Options & Volatility Engine", layout="wide")
st.title("Quantitative Options Pricing & Volatility Engine")
st.markdown("Modular Black-Scholes-Merton pricing engine, Newton-Raphson IV solver, and live market skew analyzer.")

# --- SIDEBAR: THEORETICAL PRICING ---
st.sidebar.header("Model Parameters")
S = st.sidebar.number_input("Spot Price ($)", value=500.0, step=1.0)
K = st.sidebar.number_input("Strike Price ($)", value=500.0, step=1.0)
days = st.sidebar.slider("Days to Expiration", 1, 365, 30)
r = st.sidebar.slider("Risk-Free Rate (%)", 0.0, 10.0, 4.5) / 100.0
sigma = st.sidebar.slider("Volatility (%)", 5.0, 150.0, 20.0) / 100.0
opt_type = st.sidebar.selectbox("Contract Type", ["call", "put"])

engine = BlackScholesEngine(S=S, K=K, T=days / 365.0, r=r, sigma=sigma)
price = engine.price(opt_type)
greeks = engine.greeks(opt_type)

st.subheader("1. Analytical Valuation & Risk Sensitivities (Greeks)")
cols = st.columns(6)
cols[0].metric("Fair Value", f"${price:.2f}")
cols[1].metric("Delta (Δ)", f"{greeks['delta']:.4f}")
cols[2].metric("Gamma (Γ)", f"{greeks['gamma']:.4f}")
cols[3].metric("Theta (Θ/day)", f"{greeks['theta']:.4f}")
cols[4].metric("Vega (ν/1%)", f"{greeks['vega']:.4f}")
cols[5].metric("Rho (ρ/1%)", f"{greeks['rho']:.4f}")

st.divider()

# --- LIVE MARKET ANALYSIS ---
st.subheader("2. Live International Options Chain & Volatility Skew")
ticker_symbol = st.text_input("Enter Liquid Ticker (e.g., SPY, QQQ, AAPL, NVDA):", value="SPY").upper()

if ticker_symbol:
    try:
        ticker = yf.Ticker(ticker_symbol)
        expirations = ticker.options
        selected_exp = st.selectbox("Select Expiration Cycle:", expirations[:6])

        spot_price = ticker.history(period="1d")["Close"].iloc[-1]
        hist = ticker.history(period="3mo")
        hist["Log_Ret"] = np.log(hist["Close"] / hist["Close"].shift(1))
        realized_vol = hist["Log_Ret"].std() * np.sqrt(252) * 100

        st.info(f"**{ticker_symbol} Spot:** ${spot_price:.2f} | **30-Day Annualized Realized Vol:** {realized_vol:.2f}%")

        calls = ticker.option_chain(selected_exp).calls
        filtered = calls[(calls["strike"] >= spot_price * 0.85) & (calls["strike"] <= spot_price * 1.15)].copy()

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=filtered["strike"],
            y=filtered["impliedVolatility"] * 100,
            mode="lines+markers",
            name="Market Implied Vol (%)"
        ))
        fig.add_hline(y=realized_vol, line_dash="dash", line_color="red", annotation_text=f"Realized Vol ({realized_vol:.1f}%)")
        fig.add_vline(x=spot_price, line_dash="dot", line_color="green", annotation_text="Spot Price")
        fig.update_layout(
            title=f"{ticker_symbol} Volatility Smile & Risk Premium (Exp: {selected_exp})",
            xaxis_title="Strike Price ($)",
            yaxis_title="Annualized Volatility (%)",
            template="plotly_dark"
        )
        st.plotly_chart(fig, use_container_width=True)

        with st.expander("Inspect Filtered Options Chain"):
            st.dataframe(filtered[["contractSymbol", "strike", "lastPrice", "bid", "ask", "volume", "openInterest", "impliedVolatility"]])

    except Exception as e:
        st.warning(f"Market data temporarily unavailable ({e}). Try another liquid ticker.")
