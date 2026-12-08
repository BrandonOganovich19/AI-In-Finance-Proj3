"""Tests for the investment component and the corporate -> investment handoff."""
import copy
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from app import integration
from app.corporate import acn_fcff
from app.investment import acn_sleeve as s
from app.investment import engine as eng

PROJECT2_ENGINE_SHA = "0d6f6456e4d5a6ef7b715c34691caadc182c6512faf952bf2e445a8fcacd13c7"  # d03e98c, LF


@pytest.fixture(scope="module")
def inputs():
    return s.load_inputs()


@pytest.fixture(scope="module")
def sleeve(inputs):
    prices, acn, _, p = inputs
    return s.build_sleeve(prices, acn, p)


@pytest.fixture(scope="module")
def result():
    return integration.run()


# ---- reuse is honest -------------------------------------------------------------------
def test_project2_engine_is_byte_identical():
    text = Path(eng.__file__).read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(text).hexdigest() == PROJECT2_ENGINE_SHA


def test_project2_data_files_are_unchanged():
    expected = {  # data/SOURCES_project2.md
        "prices.csv": "1f8d978bbacddbcc6c80e5b87cc6809011aa3d42aea85a0a3891bff676db003b",
        "DGS10_vintage_2026-09-30.csv": "213908baaefee0ee1b37bcd02cde846fa3c9975a1c9bbfb1f320e2cf4e029ec2",
    }
    for name, sha in expected.items():
        assert hashlib.sha256((s.DATA / name).read_bytes()).hexdigest() == sha, name


# ---- known answer: without ACN the sleeve reproduces Project 2 --------------------------
def test_unattractive_acn_reproduces_project2_portfolio(inputs, sleeve):
    prices, _, _, p = inputs
    est7 = eng.estimates(prices, p)
    p2 = eng.optimise(est7, dict(p, current=None))
    pick = s.choose(sleeve, acn_mu=-1.0)
    assert pick["acn_weight"] == 0.0
    np.testing.assert_allclose(pick["weights"][:7], p2, atol=1e-12)
    assert pick["net_return"] == pytest.approx(float(eng.measures(p2, est7, dict(p, current=None))["net_return"][0]))


def test_seven_fund_estimates_unchanged_by_adding_acn(inputs):
    prices, acn, _, p = inputs
    est7 = eng.estimates(prices, p)
    est8 = s.estimates8(prices, acn, p, acn_mu=0.05)
    np.testing.assert_allclose(est8["mu"][:7], est7["mu"], atol=0)
    np.testing.assert_allclose(est8["cov"][:7, :7], est7["cov"], atol=1e-14)


# ---- convention and limits -------------------------------------------------------------
def test_acn_return_equals_mandate_equity_return_at_fair_value(inputs):
    p = inputs[3]
    assert s.acn_expected_return(200.0, 200.0, p) == pytest.approx(p["yield_10y"] + p["equity_premium"])


def test_acn_return_convention_known_answer(inputs):
    p = inputs[3]   # base case at $229.68, yield 5.26% on 2026-09-29, premium 3.5%
    assert s.acn_expected_return(214.73, 229.68, p) == pytest.approx(0.0526 + 0.035 + (214.73 / 229.68) ** 0.2 - 1)


def test_chosen_portfolio_respects_every_limit_even_when_acn_is_very_attractive(sleeve):
    pick = s.choose(sleeve, acn_mu=0.40)
    p = sleeve.p
    w = pick["weights"]
    assert pick["acn_weight"] == pytest.approx(s.ISSUER_CAP)       # capped, not more
    assert w.sum() == pytest.approx(1.0) and (w >= -1e-12).all()
    assert pick["stock"] <= p["equity_max"] + 1e-9                  # ACN counts as stock
    assert w[eng.ASSETS.index("BIL")] >= p["reserve_min"] - 1e-9
    assert w[:s.ACN].max() <= p["fund_max"] + 1e-9
    assert pick["loss"] <= p["loss_limit"] + 1e-9


def test_acn_weight_never_falls_as_price_falls(sleeve):
    weights = [s.choose(sleeve, s.acn_expected_return(214.73, price, sleeve.p))["acn_weight"]
               for price in np.linspace(260, 120, 29)]
    assert all(b >= a - 1e-12 for a, b in zip(weights, weights[1:]))


def test_entry_price_is_the_switch_point(sleeve):
    entry = s.entry_price(sleeve, 214.73, price_hi=229.68)
    w = lambda price: s.choose(sleeve, s.acn_expected_return(214.73, price, sleeve.p))["acn_weight"]
    assert w(entry - 0.01) > 0
    assert w(entry + 0.01) == 0


# ---- the handoff -------------------------------------------------------------------------
def test_handoff_passes_the_corporate_values_unchanged(result):
    v, rows = result["valuation"], result["decision"]["rows"]
    for r in rows:
        assert r["value_per_share"] == v[r["case"]]
    assert [r["case"] for r in rows] == ["low", "base", "high"]


def test_handoff_is_material_a_corporate_driver_moves_the_investment_answer():
    """Raise base-case growth: the value rises, so ACN's expected return and entry price rise."""
    drivers = acn_fcff.load_drivers()
    before = integration.run(drivers)["decision"]["rows"][1]
    up = copy.deepcopy(drivers)
    up["cases"]["base"]["growth"] = [g + 0.01 for g in up["cases"]["base"]["growth"]]
    after = integration.run(up)["decision"]["rows"][1]
    assert after["value_per_share"] > before["value_per_share"]
    assert after["acn_expected_return"] > before["acn_expected_return"]
    assert after["entry_price"] > before["entry_price"]


def test_integrated_entry_price_is_the_switch_point_with_revaluation(result, sleeve):
    """At the reported base entry price, re-valuing ACN at that price, the weight switches on."""
    entry = result["decision"]["rows"][1]["entry_price"]
    drivers = acn_fcff.load_drivers()

    def weight(price):
        d = copy.deepcopy(drivers)
        d["market"]["price"] = price
        value = acn_fcff.value_case("base", d)["per_share"]
        return s.choose(sleeve, s.acn_expected_return(value, price, sleeve.p))["acn_weight"]

    assert weight(entry - 0.01) > 0
    assert weight(entry + 0.01) == 0


def test_mismatched_acn_dates_are_refused(tmp_path, monkeypatch):
    bad = pd.read_csv(s.ACN_PRICES_FILE)
    bad.loc[5, "Date"] = "2022-03-30"
    path = tmp_path / "acn_prices.csv"
    bad.to_csv(path, index=False)
    monkeypatch.setattr(s, "ACN_PRICES_FILE", path)
    with pytest.raises(ValueError, match="do not match"):
        s.load_inputs()
