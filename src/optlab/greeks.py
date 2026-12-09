"""Analytic Black-Scholes greeks for European options."""

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.stats import norm


def bs_greeks(
    S0: ArrayLike,
    K: float,
    r: float,
    sigma: float,
    T: float,
    option: str = "call",
) -> dict[str, NDArray[np.float64]]:
    """Return the analytic Black-Scholes greeks (delta, gamma, vega, theta, rho)."""
    res = {}
    S0 = np.asarray(S0, dtype=float)
    d1 = ( np.log(S0/K) + (r + sigma**2 /2) * T ) / ( sigma * np.sqrt(T) )
    d2 = d1 - sigma * np.sqrt(T)
    res["gamma"] = norm.pdf(d1) / (S0 * sigma * np.sqrt(T))
    res["vega"] = S0 * norm.pdf(d1) * np.sqrt(T)
    if option == "call" :
        res["delta"] = norm.cdf(d1)
        res["theta"] = - S0 * norm.pdf(d1) * sigma / (2*np.sqrt(T)) - r * K * np.exp(-r*T) * norm.cdf(d2)
        res["rho"] = K * T * np.exp(-r*T) * norm.cdf(d2)
        return(res)
    elif option == "put" :
        res["delta"] = norm.cdf(d1) - 1
        res["theta"] = - S0 * norm.pdf(d1) * sigma / (2*np.sqrt(T)) + r * K * np.exp(-r*T) * norm.cdf(-d2)
        res["rho"] = - K * T * np.exp(-r*T) * norm.cdf(-d2)
        return(res)
    else :
        raise ValueError(" option must be call or put ")
