import numpy as np
import pytest

from optlab.black_scholes import bs_price
from optlab.greeks import bs_greeks

S0, K, R, SIGMA, T = 100.0, 100.0, 0.03, 0.20, 1.0
H = 1e-4  # bump size for finite differences


def test_returns_the_five_greeks() -> None:
    g = bs_greeks(S0, K, R, SIGMA, T)
    assert set(g) == {"delta", "gamma", "vega", "theta", "rho"}


def test_atm_call_reference_values() -> None:
    g = bs_greeks(S0, K, R, SIGMA, T)
    assert float(g["delta"]) == pytest.approx(0.5987063256829237, abs=1e-10)
    assert float(g["gamma"]) == pytest.approx(0.019333405840142464, abs=1e-10)
    assert float(g["vega"]) == pytest.approx(38.66681168028493, abs=1e-8)
    assert float(g["theta"]) == pytest.approx(-5.380398043561674, abs=1e-8)
    assert float(g["rho"]) == pytest.approx(50.457229184439356, abs=1e-8)


@pytest.mark.parametrize("option", ["call", "put"])
@pytest.mark.parametrize("spot", [80.0, 100.0, 120.0])
def test_match_finite_differences(option: str, spot: float) -> None:
    g = bs_greeks(spot, K, R, SIGMA, T, option)

    def p(s=spot, r=R, v=SIGMA, t=T):
        return float(bs_price(s, K, r, v, t, option))

    delta_fd = (p(s=spot + H) - p(s=spot - H)) / (2 * H)
    gamma_fd = (p(s=spot + 0.01) - 2 * p() + p(s=spot - 0.01)) / 0.01**2
    vega_fd = (p(v=SIGMA + H) - p(v=SIGMA - H)) / (2 * H)
    theta_fd = -(p(t=T + H) - p(t=T - H)) / (2 * H)  # theta = dC/dt = -dC/dT
    rho_fd = (p(r=R + H) - p(r=R - H)) / (2 * H)

    assert float(g["delta"]) == pytest.approx(delta_fd, abs=1e-6)
    assert float(g["gamma"]) == pytest.approx(gamma_fd, abs=1e-5)
    assert float(g["vega"]) == pytest.approx(vega_fd, abs=1e-5)
    assert float(g["theta"]) == pytest.approx(theta_fd, abs=1e-5)
    assert float(g["rho"]) == pytest.approx(rho_fd, abs=1e-5)


def test_call_put_relations() -> None:
    c = bs_greeks(S0, 110.0, R, SIGMA, T, "call")
    p = bs_greeks(S0, 110.0, R, SIGMA, T, "put")
    assert float(c["delta"] - p["delta"]) == pytest.approx(1.0)
    assert float(c["gamma"]) == pytest.approx(float(p["gamma"]))
    assert float(c["vega"]) == pytest.approx(float(p["vega"]))


def test_black_scholes_pde_holds() -> None:
    # theta + r S delta + 1/2 sigma^2 S^2 gamma - r C = 0, for any spot
    spots = np.linspace(60.0, 140.0, 9)
    g = bs_greeks(spots, K, R, SIGMA, T)
    c = bs_price(spots, K, R, SIGMA, T)
    residual = g["theta"] + R * spots * g["delta"] + 0.5 * SIGMA**2 * spots**2 * g["gamma"] - R * c
    np.testing.assert_allclose(residual, 0.0, atol=1e-10)


def test_signs_and_bounds() -> None:
    spots = np.linspace(50.0, 150.0, 21)
    c = bs_greeks(spots, K, R, SIGMA, T, "call")
    p = bs_greeks(spots, K, R, SIGMA, T, "put")
    assert np.all((c["delta"] > 0) & (c["delta"] < 1))
    assert np.all((p["delta"] > -1) & (p["delta"] < 0))
    assert np.all(c["gamma"] > 0) and np.all(c["vega"] > 0)
    assert np.all(c["rho"] > 0) and np.all(p["rho"] < 0)
    assert np.all(c["theta"] < 0)


def test_unknown_option_type_raises() -> None:
    with pytest.raises(ValueError):
        bs_greeks(S0, K, R, SIGMA, T, option="straddle")
