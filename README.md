# Quantitative Options Pricing & Volatility Engine

An end-to-end quantitative research and options analytics repository built in Python. It combines an analytical **Black-Scholes-Merton pricing engine**, a **Newton-Raphson Implied Volatility solver**, empirical **Jupyter Notebook research**, and an interactive **Streamlit dashboard**.

## Project Architecture
- `src/black_scholes.py`: Modular OOP implementation of Black-Scholes pricing, first- and second-order Greeks ($\Delta, \Gamma, \Theta, \nu, \rho$), and a Newton-Raphson root-finding solver for Implied Volatility.
- `notebooks/01_options_volatility_research.ipynb`: Empirical study on SPY options analyzing realized vs. implied volatility spread (Volatility Risk Premium), negative volatility skew, and term structure.
- `app.py`: Interactive Streamlit web application for real-time options chain visualization and sensitivity testing.

## Quickstart
```bash
git clone https://github.com
cd options-pricing-volatility-engine
pip install -r requirements.txt
streamlit run app.py
```
