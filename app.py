import streamlit as st
import yfinance as yf
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from black_scholes import BlackScholesEngine

# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Quant Options Engine",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# CUSTOM CSS — MOBILE + DESKTOP
# ============================================================

st.markdown("""
<style>

/* ---------- GLOBAL ---------- */

.stApp {
    background:
        radial-gradient(circle at 10% 0%, #172554 0%, transparent 28%),
        radial-gradient(circle at 90% 10%, #312e81 0%, transparent 25%),
        #070b14;
    color: #F8FAFC;
}

.block-container {
    max-width: 1500px;
    padding-top: 1rem !important;
    padding-bottom: 2rem !important;
}

/* ---------- TEXT ---------- */

h1, h2, h3, h4, p, label, span {
    color: #F8FAFC !important;
}

[data-testid="stMarkdownContainer"] p {
    color: #CBD5E1 !important;
}

/* ---------- SIDEBAR ---------- */

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f172a, #111827) !important;
    border-right: 1px solid #263247;
}

section[data-testid="stSidebar"] * {
    color: #F8FAFC !important;
}

/* ---------- INPUTS ---------- */

input,
textarea,
div[data-baseweb="select"] > div {
    background-color: #172033 !important;
    color: #FFFFFF !important;
    border: 1px solid #334155 !important;
    border-radius: 8px !important;
}

/* ---------- BUTTONS ---------- */

.stButton > button {
    width: 100%;
    border-radius: 8px;
    border: 1px solid #38BDF8;
    background: #122033;
    color: #38BDF8 !important;
    font-weight: 700;
    min-height: 38px;
}

.stButton > button:hover {
    background: #1e3a5f;
    border-color: #67e8f9;
}

/* ---------- HERO ---------- */

.hero {
    background:
        linear-gradient(135deg, rgba(15,23,42,.97), rgba(30,41,59,.92));
    border: 1px solid #334155;
    border-left: 5px solid #38BDF8;
    border-radius: 16px;
    padding: 18px 20px;
    margin-bottom: 16px;
    box-shadow: 0 10px 30px rgba(0,0,0,.25);
}

.hero-title {
    font-size: clamp(22px, 3vw, 34px);
    font-weight: 800;
    color: #38BDF8 !important;
    line-height: 1.2;
}

.hero-sub {
    font-size: 14px;
    color: #CBD5E1 !important;
    margin-top: 7px;
    line-height: 1.5;
}

/* ---------- SECTION ---------- */

.section-title {
    font-size: 18px;
    font-weight: 800;
    margin: 20px 0 10px;
    padding: 9px 12px;
    border-left: 4px solid #10B981;
    background: rgba(16,185,129,.07);
    border-radius: 0 8px 8px 0;
}

/* ---------- KPI ---------- */

.kpi {
    background: linear-gradient(145deg, #111827, #172033);
    border: 1px solid #263247;
    border-radius: 12px;
    padding: 13px 10px;
    text-align: center;
    min-height: 105px;
    box-shadow: 0 7px 20px rgba(0,0,0,.18);
}

.kpi-label {
    color: #94A3B8 !important;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: .7px;
    font-weight: 700;
}

.kpi-value {
    font-size: 22px;
    font-weight: 800;
    margin-top: 6px;
}

.kpi-desc {
    font-size: 10px;
    color: #64748B !important;
    margin-top: 4px;
}

/* ---------- INFO CARDS ---------- */

.info-card {
    background: #111827;
    border: 1px solid #263247;
    border-radius: 12px;
    padding: 13px;
    margin-top: 8px;
}

.info-title {
    font-size: 14px;
    font-weight: 800;
    margin-bottom: 5px;
}

.info-text {
    color: #CBD5E1 !important;
    font-size: 12px;
    line-height: 1.5;
}

/* ---------- STATUS ---------- */

.status {
    padding: 9px 12px;
    border-radius: 9px;
    font-size: 12px;
    font-weight: 700;
    margin: 7px 0;
}

.status-green {
    background: rgba(16,185,129,.12);
    border: 1px solid rgba(16,185,129,.35);
    color: #6EE7B7 !important;
}

.status-blue {
    background: rgba(56,189,248,.12);
    border: 1px solid rgba(56,189,248,.35);
    color: #7DD3FC !important;
}

.status-orange {
    background: rgba(245,158,11,.12);
    border: 1px solid rgba(245,158,11,.35);
    color: #FCD34D !important;
}

.status-red {
    background: rgba(244,63,94,.12);
    border: 1px solid rgba(244,63,94,.35);
    color: #FDA4AF !important;
}

/* ---------- MOBILE ---------- */

@media (max-width: 768px) {

    .block-container {
        padding: .7rem .65rem 1.5rem !important;
    }

    .hero {
        padding: 14px;
        margin-bottom: 10px;
    }

    .hero-title {
        font-size: 21px;
    }

    .hero-sub {
        font-size: 12px;
    }

    .section-title {
        font-size: 15px;
        margin-top: 14px;
    }

    .kpi {
        min-height: 90px;
        padding: 10px 5px;
    }

    .kpi-value {
        font-size: 18px;
    }

    .kpi-label {
        font-size: 9px;
    }

    .kpi-desc {
        display: none;
    }

    div[data-testid="stHorizontalBlock"] {
        gap: .45rem !important;
    }

    .stPlotlyChart {
        overflow-x: hidden !important;
    }
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def safe_engine(s, k, t, rate, volatility):
    return BlackScholesEngine(
        S=float(s),
        K=float(k),
        T=float(t),
        r=float(rate),
        sigma=float(volatility)
    )


def get_greeks(s, k, t, rate, volatility, option_type):
    engine = safe_engine(s, k, t, rate, volatility)
    return engine.greeks(option_type)


def chart_layout(fig, height=330):
    fig.update_layout(
        height=height,
        paper_bgcolor="#111827",
        plot_bgcolor="#080d18",
        font=dict(
            color="#E2E8F0",
            size=11
        ),
        margin=dict(
            l=45,
            r=20,
            t=45,
            b=45
        ),
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.01,
            x=0
        ),
        xaxis=dict(
            gridcolor="#1E293B",
            zerolinecolor="#334155"
        ),
        yaxis=dict(
            gridcolor="#1E293B",
            zerolinecolor="#334155"
        )
    )
    return fig


def intrinsic_value(spot, strike, option_type):
    if option_type == "call":
        return max(0, spot - strike)
    return max(0, strike - spot)


# ============================================================
# HERO
# ============================================================

st.markdown("""
<div class="hero">
    <div class="hero-title">📊 Quant Options Pricing Engine</div>
    <div class="hero-sub">
        Black-Scholes-Merton • Greeks • Payoff Analysis •
        Implied Volatility • Volatility Skew • Risk Analytics
    </div>
</div>
""", unsafe_allow_html=True)


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.markdown("## ⚙️ Option Setup")
st.sidebar.caption("Configure the option contract below.")

opt_type = st.sidebar.radio(
    "Contract Type",
    ["call", "put"],
    horizontal=True
)

S = st.sidebar.number_input(
    "Spot Price ($)",
    min_value=0.01,
    value=500.0,
    step=5.0
)

K = st.sidebar.number_input(
    "Strike Price ($)",
    min_value=0.01,
    value=500.0,
    step=5.0
)

days = st.sidebar.slider(
    "Days to Expiration",
    min_value=1,
    max_value=365,
    value=30
)

r = st.sidebar.slider(
    "Risk-Free Rate (%)",
    min_value=0.0,
    max_value=15.0,
    value=4.5,
    step=0.1
) / 100

sigma = st.sidebar.slider(
    "Implied Volatility (%)",
    min_value=5.0,
    max_value=150.0,
    value=20.0,
    step=0.5
) / 100


# Quick strike buttons

st.sidebar.markdown("### 🎯 Quick Strike")

b1, b2, b3 = st.sidebar.columns(3)

if b1.button("OTM"):
    K = S * (1.05 if opt_type == "call" else 0.95)

if b2.button("ATM"):
    K = S

if b3.button("ITM"):
    K = S * (0.95 if opt_type == "call" else 1.05)


# ============================================================
# BASIC CALCULATIONS
# ============================================================

T = days / 365

engine = safe_engine(
    S,
    K,
    T,
    r,
    sigma
)

price = engine.price(opt_type)
greeks = engine.greeks(opt_type)

intrinsic = intrinsic_value(
    S,
    K,
    opt_type
)

time_value = max(0, price - intrinsic)

moneyness = S / K


if opt_type == "call":

    if S > K:
        moneyness_label = "ITM"
    elif abs(S - K) < 0.0001:
        moneyness_label = "ATM"
    else:
        moneyness_label = "OTM"

else:

    if S < K:
        moneyness_label = "ITM"
    elif abs(S - K) < 0.0001:
        moneyness_label = "ATM"
    else:
        moneyness_label = "OTM"


# ============================================================
# CONTRACT SUMMARY
# ============================================================

st.markdown(
    '<div class="section-title">📋 Contract Overview</div>',
    unsafe_allow_html=True
)

c1, c2, c3, c4 = st.columns(4)

summary = [
    ("Contract", opt_type.upper(), "#38BDF8"),
    ("Moneyness", moneyness_label, "#10B981"),
    ("Expiration", f"{days} Days", "#F59E0B"),
    ("Volatility", f"{sigma*100:.1f}%", "#A78BFA"),
]

for col, (label, value, accent) in zip(
    [c1, c2, c3, c4],
    summary
):

    col.markdown(
        f"""
        <div class="kpi" style="border-top:3px solid {accent};">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value" style="color:{accent};">
                {value}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# GREEKS
# ============================================================

st.markdown(
    '<div class="section-title">📐 Option Value & Greeks</div>',
    unsafe_allow_html=True
)

kpis = [
    (
        "Fair Value",
        f"${price:.2f}",
        "#10B981",
        "Estimated theoretical option price"
    ),
    (
        "Delta Δ",
        f"{greeks['delta']:.4f}",
        "#38BDF8",
        "Price sensitivity to $1 spot move"
    ),
    (
        "Gamma Γ",
        f"{greeks['gamma']:.4f}",
        "#818CF8",
        "Change in Delta"
    ),
    (
        "Theta Θ",
        f"{greeks['theta']:.4f}",
        "#F43F5E",
        "Daily time decay"
    ),
    (
        "Vega ν",
        f"{greeks['vega']:.4f}",
        "#F59E0B",
        "Sensitivity to volatility"
    ),
    (
        "Rho ρ",
        f"{greeks['rho']:.4f}",
        "#C084FC",
        "Sensitivity to interest rates"
    )
]

cols = st.columns(6)

for col, (label, value, accent, desc) in zip(cols, kpis):

    col.markdown(
        f"""
        <div class="kpi" style="border-top:3px solid {accent};">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value" style="color:{accent};">
                {value}
            </div>
            <div class="kpi-desc">{desc}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# SIMPLE INTERPRETATION
# ============================================================

st.markdown(
    '<div class="section-title">💡 What Does This Mean?</div>',
    unsafe_allow_html=True
)

i1, i2, i3 = st.columns(3)

with i1:

    delta_abs = abs(greeks["delta"])

    st.markdown(
        f"""
        <div class="info-card">
            <div class="info-title" style="color:#38BDF8;">
                📈 Delta Interpretation
            </div>
            <div class="info-text">
                For every $1 move in the underlying,
                the option price changes approximately
                <b>${delta_abs:.2f}</b>, all else equal.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

with i2:

    st.markdown(
        f"""
        <div class="info-card">
            <div class="info-title" style="color:#F43F5E;">
                ⏳ Time Decay
            </div>
            <div class="info-text">
                Theta is <b>{greeks["theta"]:.4f}</b>.
                This represents the approximate daily
                loss in option value from time decay.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

with i3:

    st.markdown(
        f"""
        <div class="info-card">
            <div class="info-title" style="color:#F59E0B;">
                🌊 Volatility Sensitivity
            </div>
            <div class="info-text">
                Vega is <b>{greeks["vega"]:.4f}</b>.
                Higher volatility generally increases
                the theoretical value of options.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# PRICE / PAYOFF ANALYSIS
# ============================================================

st.markdown(
    '<div class="section-title">📈 Price & Payoff Analysis</div>',
    unsafe_allow_html=True
)

spot_range = np.linspace(
    max(0.01, S * 0.70),
    S * 1.30,
    100
)

bs_prices = []
intrinsic_prices = []
delta_curve = []
gamma_curve = []

for spot in spot_range:

    e = safe_engine(
        spot,
        K,
        T,
        r,
        sigma
    )

    bs_prices.append(
        e.price(opt_type)
    )

    g = e.greeks(opt_type)

    delta_curve.append(
        g["delta"]
    )

    gamma_curve.append(
        g["gamma"]
    )

    intrinsic_prices.append(
        intrinsic_value(
            spot,
            K,
            opt_type
        )
    )


left, right = st.columns(2)


# ---------- PRICE CHART ----------

with left:

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=spot_range,
            y=bs_prices,
            mode="lines",
            name="BS Fair Value",
            line=dict(
                color="#10B981",
                width=3
            )
        )
    )

    fig.add_trace(
        go.Scatter(
            x=spot_range,
            y=intrinsic_prices,
            mode="lines",
            name="Intrinsic Value",
            line=dict(
                color="#38BDF8",
                width=2,
                dash="dash"
            )
        )
    )

    fig.add_vline(
        x=S,
        line_dash="dot",
        line_color="#F59E0B",
        annotation_text="Current Spot"
    )

    fig.add_vline(
        x=K,
        line_dash="dot",
        line_color="#A78BFA",
        annotation_text="Strike"
    )

    fig.update_layout(
        title="Option Value vs Spot Price",
        xaxis_title="Underlying Price ($)",
        yaxis_title="Option Value ($)"
    )

    chart_layout(fig)

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "displayModeBar": False,
            "responsive": True
        }
    )


# ---------- DELTA/GAMMA ----------

with right:

    fig = make_subplots(
        specs=[[{"secondary_y": True}]]
    )

    fig.add_trace(
        go.Scatter(
            x=spot_range,
            y=delta_curve,
            name="Delta",
            line=dict(
                color="#38BDF8",
                width=3
            )
        ),
        secondary_y=False
    )

    fig.add_trace(
        go.Scatter(
            x=spot_range,
            y=gamma_curve,
            name="Gamma",
            line=dict(
                color="#F43F5E",
                width=3
            )
        ),
        secondary_y=True
    )

    fig.add_vline(
        x=S,
        line_dash="dot",
        line_color="#F59E0B"
    )

    fig.update_yaxes(
        title_text="Delta",
        secondary_y=False
    )

    fig.update_yaxes(
        title_text="Gamma",
        secondary_y=True
    )

    fig.update_layout(
        title="Delta & Gamma Exposure",
        xaxis_title="Underlying Price ($)"
    )

    chart_layout(fig)

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "displayModeBar": False,
            "responsive": True
        }
    )


# ============================================================
# VALUE BREAKDOWN
# ============================================================

st.markdown(
    '<div class="section-title">💰 Option Value Breakdown</div>',
    unsafe_allow_html=True
)

v1, v2, v3 = st.columns(3)

v1.metric(
    "Market / Fair Value",
    f"${price:.2f}"
)

v2.metric(
    "Intrinsic Value",
    f"${intrinsic:.2f}"
)

v3.metric(
    "Time Value",
    f"${time_value:.2f}"
)


# ============================================================
# LIVE VOLATILITY SECTION
# ============================================================

st.markdown(
    '<div class="section-title">🌊 Live Implied Volatility & Skew</div>',
    unsafe_allow_html=True
)

ticker_col, expiry_col = st.columns([1.3, 1])

ticker_symbol = ticker_col.text_input(
    "Enter Stock / ETF Ticker",
    value="SPY",
    placeholder="SPY, QQQ, NVDA..."
).upper().strip()

live_loaded = False
expiration_list = []

spot_plot = S
rv_plot = sigma * 100 * 0.85

strikes_plot = np.linspace(
    S * 0.85,
    S * 1.15,
    25
)

iv_plot = (
    sigma * 100
    - 35 * (strikes_plot / S - 1)
    + 140 * ((strikes_plot / S - 1) ** 2)
)

caption = "Calibrated Equity Volatility Model"

if ticker_symbol:

    try:

        ticker = yf.Ticker(
            ticker_symbol
        )

        expiration_list = ticker.options

        if expiration_list:

            selected_exp = expiry_col.selectbox(
                "Expiration Date",
                expiration_list[:8]
            )

            hist = ticker.history(
                period="3mo"
            )

            if not hist.empty:

                spot_price = float(
                    hist["Close"].iloc[-1]
                )

                returns = np.log(
                    hist["Close"] /
                    hist["Close"].shift(1)
                ).dropna()

                realized_vol = (
                    returns.std()
                    * np.sqrt(252)
                    * 100
                )

                chain = ticker.option_chain(
                    selected_exp
                )

                calls = chain.calls

                filtered = calls[
                    (calls["strike"] >= spot_price * .85)
                    &
                    (calls["strike"] <= spot_price * 1.15)
                    &
                    (calls["impliedVolatility"] > 0)
                ].copy()

                if not filtered.empty:

                    live_loaded = True

                    spot_plot = spot_price

                    strikes_plot = (
                        filtered["strike"]
                        .values
                    )

                    iv_plot = (
                        filtered["impliedVolatility"]
                        .values * 100
                    )

                    rv_plot = realized_vol

                    caption = (
                        f"🟢 Live {ticker_symbol} | "
                        f"Spot ${spot_price:.2f} | "
                        f"Realized Vol {realized_vol:.1f}%"
                    )

        else:

            expiry_col.info(
                "No option expirations available."
            )

    except Exception as e:

        expiry_col.warning(
            "Live option data unavailable. "
            "Using benchmark volatility model."
        )


# ============================================================
# IV SKEW CHART
# ============================================================

fig_iv = go.Figure()

fig_iv.add_trace(
    go.Scatter(
        x=strikes_plot,
        y=iv_plot,
        mode="lines+markers",
        name="Implied Volatility",
        line=dict(
            color="#818CF8",
            width=3
        ),
        marker=dict(
            size=6,
            color="#38BDF8"
        ),
        fill="tozeroy",
        fillcolor="rgba(129,140,248,.12)"
    )
)

fig_iv.add_hline(
    y=rv_plot,
    line_dash="dash",
    line_color="#10B981",
    annotation_text=f"Realized Vol {rv_plot:.1f}%"
)

fig_iv.add_vline(
    x=spot_plot,
    line_dash="dot",
    line_color="#F59E0B",
    annotation_text="Spot"
)

fig_iv.update_layout(
    title=caption,
    xaxis_title="Strike Price ($)",
    yaxis_title="Volatility (%)"
)

chart_layout(
    fig_iv,
    height=360
)

st.plotly_chart(
    fig_iv,
    use_container_width=True,
    config={
        "displayModeBar": False,
        "responsive": True
    }
)


# ============================================================
# IV INTERPRETATION
# ============================================================

vol_premium = (
    (iv_plot[len(iv_plot)//2] - rv_plot)
    if len(iv_plot) > 0
    else 0
)

if vol_premium > 5:

    st.markdown(
        f"""
        <div class="status status-orange">
            ⚠️ Implied volatility is approximately
            <b>{vol_premium:.1f} percentage points</b>
            above realized volatility around the selected region.
            Options may be carrying a relatively high volatility premium.
        </div>
        """,
        unsafe_allow_html=True
    )

elif vol_premium < -5:

    st.markdown(
        f"""
        <div class="status status-blue">
            📉 Implied volatility is approximately
            <b>{abs(vol_premium):.1f} percentage points</b>
            below realized volatility around the selected region.
        </div>
        """,
        unsafe_allow_html=True
    )

else:

    st.markdown(
        """
        <div class="status status-green">
            🟢 Implied and realized volatility are relatively close.
            The volatility premium appears moderate.
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# BEGINNER GUIDE
# ============================================================

st.markdown(
    '<div class="section-title">📚 Quick Learning Guide</div>',
    unsafe_allow_html=True
)

with st.expander("What is Delta?"):

    st.write(
        """
        **Delta tells you how much the option price is expected
        to change when the underlying moves by $1.**

        Example:

        If Delta = 0.60 and the stock rises by $1,
        the option theoretically gains about $0.60,
        all else equal.
        """
    )

with st.expander("What is Gamma?"):

    st.write(
        """
        **Gamma measures how quickly Delta changes.**

        High Gamma means Delta can change rapidly when
        the underlying price moves.

        Gamma is especially important for options close
        to expiration and near the strike price.
        """
    )

with st.expander("What is Theta?"):

    st.write(
        """
        **Theta represents time decay.**

        As expiration approaches, an option can lose
        value simply because time is passing.

        For option buyers, negative Theta is generally
        a headwind.
        """
    )

with st.expander("What is Vega?"):

    st.write(
        """
        **Vega measures sensitivity to implied volatility.**

        If implied volatility increases,
        option values generally increase.

        This is why volatility can be extremely important
        even when the stock itself has not moved much.
        """
    )

with st.expander("What is IV Skew?"):

    st.write(
        """
        **IV Skew shows how implied volatility differs
        across different strike prices.**

        A non-flat volatility curve can reveal that the
        market prices certain strikes as carrying more
        or less perceived risk.
        """
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div style="
        text-align:center;
        margin-top:25px;
        padding:15px;
        border-top:1px solid #1E293B;
        color:#64748B;
        font-size:11px;
    ">
        Quant Options Engine • Black-Scholes-Merton Analytics
        <br>
        For educational and analytical purposes — not financial advice.
    </div>
    """,
    unsafe_allow_html=True
)
