"""Monte Carlo pricing of European options."""

import numpy as np

from optlab.gbm import simulate_terminal
from optlab.gbm import terminal_from_normals
from optlab.payoffs import call_payoff, put_payoff


def mc_price(
    S0: float,
    K: float,
    r: float,
    sigma: float,
    T: float,
    n_paths: int,
    rng: np.random.Generator,
    option: str = "call",
) -> tuple[float, float]:
    S_T=simulate_terminal(S0,r,sigma,T,n_paths, rng)
    if option == "call":
        payoff = call_payoff(S_T, K)
    elif option == "put":
        payoff = put_payoff(S_T, K)
    else :
        raise ValueError("call or put ?")
    X= np.exp(-r*T) * payoff
    price = np.mean(X)
    se = X.std(ddof=1) / np.sqrt(n_paths)
    return((float(price), float(se)))


def mc_price_antithetic(
    S0: float,
    K: float,
    r: float,
    sigma: float,
    T: float,
    n_paths: int,
    rng: np.random.Generator,
    option: str = "call",
) -> tuple[float, float]:
    """ Monte Carlo price using antithetic variates """
    if n_paths % 2 != 0 :
        raise ValueError(" Odd number not authorized ")
    else :
        Z = rng.standard_normal(n_paths//2)
        S_Tp = terminal_from_normals(S0, r, sigma, T, Z)
        S_Tm = terminal_from_normals(S0, r, sigma, T, -Z)
        if option == "call":
            payoffp = call_payoff(S_Tp, K)
            payoffm = call_payoff(S_Tm, K)
        elif option == "put":
            payoffp = put_payoff(S_Tp, K)
            payoffm = put_payoff(S_Tm, K)
        else :
            raise ValueError("call or put ?")
        Xp = np.exp(-r*T) * payoffp
        Xm = np.exp(-r*T) * payoffm
        Y = (Xp + Xm) / 2
        price = np.mean(Y)
        se = Y.std(ddof=1) / np.sqrt(n_paths//2)
        return((float(price), float(se)))


def mc_price_control_variate(
    S0: float,
    K: float,
    r: float,
    sigma: float,
    T: float,
    n_paths: int,
    rng: np.random.Generator,
    option: str = "call",
) -> tuple[float, float]:
    """ Monte Carlo price using control variates """
    S_T = simulate_terminal(S0, r, sigma, T, n_paths, rng)
    if option == "call":
        payoff = call_payoff(S_T, K)
    elif option == "put":
        payoff = put_payoff(S_T, K)
    else :
        raise ValueError("call or put ?")
    X= np.exp(-r*T) * payoff
    C = np.exp(-r*T) * S_T
    b_star = np.cov(X,C)[1][0] / np.cov(X,C)[1][1]
    Y = X - b_star *(C - S0)
    price = np.mean(Y)
    se = Y.std(ddof=1) / np.sqrt(n_paths)
    return((float(price), float(se)))

