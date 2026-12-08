"""ACN single-stock sleeve inside the Project 2 retirement mandate (investment component).

Reuses Project 2's engine.py UNCHANGED (mandate presets, estimates, the 5-point grid, the
1-in-20 bad-year loss, growth-first selection) and adds one holdable asset, ACN, capped by
the single-issuer limit from Lab 13 (8%).

The material input from the corporate side is the Edition B value range (low/base/high per
share). It becomes ACN's expected return with the convention chosen by Brandon (option B,
2026-12-03):

    ACN expected return = mandate equity return (10-yr yield + equity premium, the same
                          gross return every stock fund gets)  +  (value / price)^(1/5) - 1

The $1.71 quarterly dividend is part of the equity total return, so it is shown, not added.

Grid: ACN weight 0%, 1%, ..., 8%; the six Project 2 funds take the rest on Project 2's own
5-point grid, scaled by (1 - ACN weight). At ACN = 0% this is exactly Project 2's grid.

AI use: written with Claude (Anthropic, Claude Code) as a coding assistant. The mandate,
the convention and the decision are Brandon Oganovich's. Education, not investment advice.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from app.investment import engine as eng

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
PRICES_FILE = DATA / "prices.csv"                       # Project 2, unchanged
ACN_PRICES_FILE = DATA / "acn_prices.csv"               # scripts/download_acn_prices.py
YIELD_FILE = DATA / "DGS10_vintage_2026-09-30.csv"      # Project 2, unchanged
PRESET = "Near-retiree (about 8 years to retirement)"   # Project 2 memo's client
ISSUER_CAP = 0.08                                        # Lab 13, single issuer at most 8%
ACN_STEP = 0.01
CONVERGENCE_YEARS = 5                                    # Brandon's judgment, 2026-12-03
QUARTERLY_DIVIDEND = 1.71                                # 8-K Ex. 99.1, Oct 1, 2026 (shown only)
ASSETS8 = eng.ASSETS + ["ACN"]
ACN = len(ASSETS8) - 1
IS_STOCK8 = np.append(eng.IS_STOCK, True)
IS_CASH8 = np.append(eng.IS_CASH, False)


# ------------------------------------------------------------------ inputs
MANDATE_OVERRIDABLE = {"equity_premium", "loss_limit", "equity_max", "reserve_min", "fund_max", "cpi",
                       "real_target", "advisory_fee", "vol_mult", "yield_10y"}


def load_inputs(preset: str = PRESET, overrides: dict | None = None) -> tuple[pd.DataFrame, pd.DataFrame, dict, dict]:
    """Project 2 prices, ACN prices (same month-ends), the point-in-time yield, mandate params.
    overrides: optional {param: value} for the Locked Changed-Input Record and what-ifs (decimals)."""
    prices = eng.load_prices(PRICES_FILE)
    acn = pd.read_csv(ACN_PRICES_FILE, parse_dates=["Date"]).set_index("Date").sort_index()
    if not acn.index.equals(prices.index):
        raise ValueError("ACN month-end dates do not match the Project 2 price file.")
    if acn["ACN"].isna().any() or (acn["ACN"] <= 0).any():
        raise ValueError("ACN prices must be present and positive for every month.")
    signal = eng.signal_as_of(eng.load_yield_series(YIELD_FILE))
    p = eng.default_params(preset)
    p["yield_10y"] = signal["value_pct"] / 100
    for k, v in (overrides or {}).items():
        if k not in MANDATE_OVERRIDABLE:
            raise ValueError(f"Mandate parameter '{k}' cannot be overridden. Allowed: {sorted(MANDATE_OVERRIDABLE)}.")
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise ValueError(f"Mandate parameter '{k}' must be a number (decimal), got {v!r}.")
        p[k] = float(v)
    return prices, acn, signal, p


def mandate_equity_return(p: dict) -> float:
    """The gross expected return the Project 2 engine gives every stock fund."""
    return p["yield_10y"] + p["equity_premium"]


def acn_expected_return(value: float, price: float, p: dict, years: int = CONVERGENCE_YEARS) -> float:
    if value <= 0 or price <= 0:
        raise ValueError("Value and price must be positive.")
    return mandate_equity_return(p) + (value / price) ** (1 / years) - 1


def estimates8(prices: pd.DataFrame, acn: pd.DataFrame, p: dict, acn_mu: float) -> dict:
    """Project 2 estimates for its seven assets, plus ACN. Risk for all eight comes from the
    same monthly window; for the seven funds it is identical to engine.estimates()."""
    est7 = eng.estimates(prices, p)
    rets = prices.join(acn).pct_change().dropna()
    if p["window"]:
        rets = rets.iloc[-int(p["window"]):]
    vol = rets.std(ddof=1).values * np.sqrt(12) * p["vol_mult"]
    corr = rets.corr().values
    if not np.allclose(vol[:7], est7["vol"], rtol=0, atol=1e-12):
        raise AssertionError("ACN join changed the Project 2 risk estimates.")
    return {"mu": np.append(est7["mu"], acn_mu), "vol": vol, "corr": corr,
            "cov": np.outer(vol, vol) * corr, "months": len(rets),
            "start": rets.index[0].date().isoformat(), "end": rets.index[-1].date().isoformat()}


# ------------------------------------------------------------------ grid and rules
def grid8(cap: float = ISSUER_CAP, step: float = ACN_STEP) -> tuple[np.ndarray, np.ndarray]:
    g7 = eng.grid()                                   # six funds + zero VOO column
    levels = np.round(np.arange(0, cap + 1e-12, step), 10)
    blocks = [np.hstack([g7 * (1 - a), np.full((len(g7), 1), a)]) for a in levels]
    return np.vstack(blocks), levels


@dataclass
class Sleeve:
    """Weight-only quantities, computed once; only expected returns change with the value input."""
    W: np.ndarray
    vol: np.ndarray
    limits_ok: np.ndarray        # every limit except the loss limit (which depends on returns)
    est: dict
    p: dict


def build_sleeve(prices, acn, p, acn_mu_placeholder=0.0) -> Sleeve:
    est = estimates8(prices, acn, p, acn_mu_placeholder)
    W, _ = grid8()
    vol = np.sqrt(np.maximum(np.einsum("ij,jk,ik->i", W, est["cov"], W), 0))
    stock = W[:, IS_STOCK8].sum(axis=1)
    cash = W[:, IS_CASH8].sum(axis=1)
    largest_fund = W[:, :ACN].max(axis=1)
    ok = ((cash >= p["reserve_min"] - eng.TOL) & (stock <= p["equity_max"] + eng.TOL)
          & (largest_fund <= p["fund_max"] + eng.TOL) & (W[:, ACN] <= ISSUER_CAP + eng.TOL))
    return Sleeve(W=W, vol=vol, limits_ok=ok, est=est, p=p)


def _net(s: Sleeve, acn_mu: float) -> np.ndarray:
    mu = s.est["mu"].copy()
    mu[ACN] = acn_mu
    return s.W @ mu - s.p["advisory_fee"]            # no current portfolio -> no trading cost


def choose(s: Sleeve, acn_mu: float) -> dict:
    """Growth-first, as Project 2: highest expected net return inside every limit; ties to lower risk."""
    net = _net(s, acn_mu)
    ok = s.limits_ok & (-(net - eng.Z_95 * s.vol) <= s.p["loss_limit"] + eng.TOL)
    if not ok.any():
        return {"weights": None, "acn_weight": None}
    idx = np.flatnonzero(ok)
    best = idx[np.lexsort((s.vol[idx], np.round(-net[idx], 10)))[0]]
    w = s.W[best]
    return {"weights": w, "acn_weight": float(w[ACN]), "net_return": float(net[best]),
            "vol": float(s.vol[best]), "loss": float(max(0.0, -(net[best] - eng.Z_95 * s.vol[best]))),
            "stock": float(w[IS_STOCK8].sum()),
            "meets_objective": bool(net[best] >= s.p["cpi"] + s.p["real_target"] - eng.TOL)}


def best_return_by_acn_weight(s: Sleeve, acn_mu: float) -> pd.DataFrame:
    """For each ACN weight, the best compliant portfolio's expected return: the cost of forcing ACN in."""
    net = _net(s, acn_mu)
    ok = s.limits_ok & (-(net - eng.Z_95 * s.vol) <= s.p["loss_limit"] + eng.TOL)
    _, levels = grid8()
    rows = []
    for a in levels:
        m = ok & np.isclose(s.W[:, ACN], a)
        rows.append({"ACN weight": a, "Best expected return": float(net[m].max()) if m.any() else np.nan})
    return pd.DataFrame(rows)


def entry_price(s: Sleeve, value, price_hi: float, price_lo: float = 1.0, iters: int = 60):
    """Highest ACN price at which the mandate gives ACN a positive weight.

    value: a number (value per share held fixed) or a function price -> value per share, so the
    caller can re-value ACN at each price (the DCF's WACC uses market weights, which move with
    the price). None if ACN gets no weight even at price_lo; price_hi if it already gets weight there."""
    value_at = value if callable(value) else (lambda _price: value)

    def weight_at(price):
        return choose(s, acn_expected_return(value_at(price), price, s.p))["acn_weight"] or 0.0
    if weight_at(price_hi) > 0:
        return price_hi
    if weight_at(price_lo) == 0:
        return None
    lo, hi = price_lo, price_hi               # weight(lo) > 0, weight(hi) == 0
    for _ in range(iters):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if weight_at(mid) > 0 else (lo, mid)
    return lo


# ------------------------------------------------------------------ the decision table
def evaluate(valuation: dict, preset: str = PRESET, value_at_price: dict | None = None,
             overrides: dict | None = None) -> dict:
    """valuation: output of app.corporate.acn_fcff.valuation_range() (the handoff).
    value_at_price: optional {case: function price -> value per share} used for the entry price;
    without it the case value is held fixed. overrides: optional mandate parameters."""
    value_at_price = value_at_price or {}
    prices, acn, signal, p = load_inputs(preset, overrides)
    s = build_sleeve(prices, acn, p)
    price = valuation["price"]
    rows = []
    for case in ("low", "base", "high"):
        mu = acn_expected_return(valuation[case], price, p)
        pick = choose(s, mu)
        rows.append({"case": case, "value_per_share": valuation[case],
                     "value_gap_return": (valuation[case] / price) ** (1 / CONVERGENCE_YEARS) - 1,
                     "acn_expected_return": mu, "acn_weight": pick["acn_weight"],
                     "portfolio_return": pick.get("net_return"), "portfolio_loss": pick.get("loss"),
                     "entry_price": entry_price(s, value_at_price.get(case, valuation[case]), price_hi=price)})
    no_acn = choose(s, -1.0)    # ACN made unattractive: the Project 2 answer on this grid
    return {
        "rows": rows, "signal": signal, "params": p, "sleeve": s,
        "mandate_equity_return": mandate_equity_return(p),
        "dividend_yield_shown": 4 * QUARTERLY_DIVIDEND / price,
        "acn_vol": float(s.est["vol"][ACN]),
        "acn_corr_vti": float(s.est["corr"][ACN, eng.ASSETS.index("VTI")]),
        "risk_window": (s.est["start"], s.est["end"], s.est["months"]),
        "without_acn": no_acn,
        "mixed_time": {"risk_window_end": s.est["end"], "price_date": valuation["price_date"],
                       "valuation_date": valuation["valuation_date"]},
    }
