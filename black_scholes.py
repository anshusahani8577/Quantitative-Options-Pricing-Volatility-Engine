
import numpy as np
from scipy.stats import norm

class BlackScholesEngine:
    """
    Analytical Black-Scholes-Merton pricing, Greeks, and Implied Volatility solver.
    """
    def __init__(self, S: float, K: float, T: float, r: float, sigma: float):
        self.S = S          # Spot price
        self.K = K          # Strike price
        self.T = T          # Time to maturity (in years)
        self.r = r          # Risk-free interest rate
        self.sigma = sigma  # Volatility

    def _d1_d2(self):
        if self.T <= 0 or self.sigma <= 0:
            return 0.0, 0.0
        d1 = (np.log(self.S / self.K) + (self.r + 0.5 * self.sigma ** 2) * self.T) / (self.sigma * np.sqrt(self.T))
        d2 = d1 - self.sigma * np.sqrt(self.T)
        return d1, d2

    def price(self, option_type: str = "call") -> float:
        if self.T <= 0:
            return max(0.0, self.S - self.K) if option_type == "call" else max(0.0, self.K - self.S)
        d1, d2 = self._d1_d2()
        if option_type.lower() == "call":
            return float(self.S * norm.cdf(d1) - self.K * np.exp(-self.r * self.T) * norm.cdf(d2))
        elif option_type.lower() == "put":
            return float(self.K * np.exp(-self.r * self.T) * norm.cdf(-d2) - self.S * norm.cdf(-d1))
        raise ValueError("option_type must be 'call' or 'put'")

    def greeks(self, option_type: str = "call") -> dict:
        if self.T <= 0 or self.sigma <= 0:
            return {"delta": 0.0, "gamma": 0.0, "theta": 0.0, "vega": 0.0, "rho": 0.0}
        d1, d2 = self._d1_d2()
        pdf_d1 = norm.pdf(d1)

        gamma = pdf_d1 / (self.S * self.sigma * np.sqrt(self.T))
        vega = (self.S * pdf_d1 * np.sqrt(self.T)) / 100.0  # Per 1% change in vol

        if option_type.lower() == "call":
            delta = norm.cdf(d1)
            theta = (-(self.S * pdf_d1 * self.sigma) / (2 * np.sqrt(self.T))
                     - self.r * self.K * np.exp(-self.r * self.T) * norm.cdf(d2)) / 365.0
            rho = (self.K * self.T * np.exp(-self.r * self.T) * norm.cdf(d2)) / 100.0
        else:
            delta = norm.cdf(d1) - 1.0
            theta = (-(self.S * pdf_d1 * self.sigma) / (2 * np.sqrt(self.T))
                     + self.r * self.K * np.exp(-self.r * self.T) * norm.cdf(-d2)) / 365.0
            rho = (-self.K * self.T * np.exp(-self.r * self.T) * norm.cdf(-d2)) / 100.0

        return {
            "delta": float(delta),
            "gamma": float(gamma),
            "theta": float(theta),
            "vega": float(vega),
            "rho": float(rho)
        }

    @staticmethod
    def implied_volatility(market_price: float, S: float, K: float, T: float, r: float,
                           option_type: str = "call", tol: float = 1e-6, max_iter: int = 100) -> float:
        """
        Solves for Implied Volatility using the Newton-Raphson root-finding algorithm.
        """
        sigma = 0.25  # Initial guess
        for _ in range(max_iter):
            engine = BlackScholesEngine(S, K, T, r, sigma)
            price = engine.price(option_type)
            diff = price - market_price
            if abs(diff) < tol:
                return float(sigma)
            d1, _ = engine._d1_d2()
            vega_raw = S * norm.pdf(d1) * np.sqrt(T)
            if vega_raw < 1e-8:
                break
            sigma -= diff / vega_raw
            if sigma <= 0:
                sigma = 1e-4
        return float(sigma)
