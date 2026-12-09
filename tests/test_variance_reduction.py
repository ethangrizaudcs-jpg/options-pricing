import numpy as np
import pytest

from optlab.black_scholes import bs_price
from optlab.gbm import terminal_from_normals
from optlab.montecarlo import mc_price, mc_price_antithetic

S0, K, R, SIGMA, T = 100.0, 100.0, 0.03, 0.20, 1.0
N = 200_000


def test_terminal_from_normals_formula() -> None:
    Z = np.array([-1.0, 0.0, 2.0])
    expected = S0 * np.exp((R - SIGMA**2 / 2) * T + SIGMA * np.sqrt(T) * Z)
    assert np.allclose(terminal_from_normals(S0, R, SIGMA, T, Z), expected)


def test_antithetic_returns_price_and_std_error() -> None:
    price, se = mc_price_antithetic(S0, K, R, SIGMA, T, 1000, rng=np.random.default_rng(0))
    assert isinstance(price, float) and isinstance(se, float)
    assert se > 0


@pytest.mark.parametrize("option", ["call", "put"])
@pytest.mark.parametrize("strike", [80.0, 100.0, 120.0])
def test_antithetic_matches_black_scholes(option: str, strike: float) -> None:
    price, se = mc_price_antithetic(S0, strike, R, SIGMA, T, N, np.random.default_rng(1), option)
    assert abs(price - bs_price(S0, strike, R, SIGMA, T, option)) < 4 * se


def test_antithetic_is_reproducible() -> None:
    a = mc_price_antithetic(S0, K, R, SIGMA, T, N, rng=np.random.default_rng(7))
    b = mc_price_antithetic(S0, K, R, SIGMA, T, N, rng=np.random.default_rng(7))
    assert a == b


def test_antithetic_reduces_std_error_at_same_cost() -> None:
    # Same total number of simulated paths for both estimators.
    _, se_plain = mc_price(S0, K, R, SIGMA, T, N, rng=np.random.default_rng(2))
    _, se_anti = mc_price_antithetic(S0, K, R, SIGMA, T, N, rng=np.random.default_rng(2))
    assert se_anti < 0.85 * se_plain


def test_antithetic_odd_n_paths_raises() -> None:
    with pytest.raises(ValueError):
        mc_price_antithetic(S0, K, R, SIGMA, T, 1001, rng=np.random.default_rng(0))


def test_antithetic_unknown_option_raises() -> None:
    with pytest.raises(ValueError):
        mc_price_antithetic(S0, K, R, SIGMA, T, 1000, np.random.default_rng(0), "straddle")


# --- Control variate (discounted terminal spot, known mean S0) ---

from optlab.montecarlo import mc_price_control_variate  # noqa: E402


def test_control_variate_returns_price_and_std_error() -> None:
    price, se = mc_price_control_variate(S0, K, R, SIGMA, T, 1000, rng=np.random.default_rng(0))
    assert isinstance(price, float) and isinstance(se, float)
    assert se > 0


@pytest.mark.parametrize("option", ["call", "put"])
@pytest.mark.parametrize("strike", [80.0, 100.0, 120.0])
def test_control_variate_matches_black_scholes(option: str, strike: float) -> None:
    price, se = mc_price_control_variate(S0, strike, R, SIGMA, T, N, np.random.default_rng(1), option)
    assert abs(price - bs_price(S0, strike, R, SIGMA, T, option)) < 4 * se


def test_control_variate_is_exact_for_zero_strike_call() -> None:
    # With K = 0 the payoff IS the control: b = 1 and every corrected sample equals S0.
    price, se = mc_price_control_variate(S0, 0.0, R, SIGMA, T, 1000, rng=np.random.default_rng(3))
    assert abs(price - S0) < 1e-8
    assert se < 1e-8


def test_control_variate_reduces_std_error() -> None:
    _, se_plain = mc_price(S0, K, R, SIGMA, T, N, rng=np.random.default_rng(2))
    _, se_cv = mc_price_control_variate(S0, K, R, SIGMA, T, N, rng=np.random.default_rng(2))
    assert se_cv < 0.5 * se_plain


def test_control_variate_beats_antithetic_atm_call() -> None:
    _, se_anti = mc_price_antithetic(S0, K, R, SIGMA, T, N, rng=np.random.default_rng(4))
    _, se_cv = mc_price_control_variate(S0, K, R, SIGMA, T, N, rng=np.random.default_rng(4))
    assert se_cv < se_anti


def test_control_variate_unknown_option_raises() -> None:
    with pytest.raises(ValueError):
        mc_price_control_variate(S0, K, R, SIGMA, T, 1000, np.random.default_rng(0), "straddle")
