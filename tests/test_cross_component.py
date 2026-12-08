"""THE CROSS-COMPONENT TEST (capstone base requirement 5).

(1) A contradiction between the components: the DCF prices ACN's equity at Ke = 10.56%
    (5.11% + 1.09 x 5.0%), while the mandate credits every stock, ACN included, with
    5.26% + 3.5% = 8.76%. The test checks that the system detects this, measures it, and shows
    that it is decision-relevant (removing it either way changes whether ACN is held).
    These are characterisation tests: if someone aligns the premiums, they fail on purpose, so
    the memo and the record are revisited.
(2) A failure of an input both components share: the ACN price. A price dated before the 10-K
    behind the valuation was public, or a non-positive price, must stop the run.
"""
import copy

import pytest

from app import checks, integration
from app.corporate import acn_fcff
from app.investment import acn_sleeve

DRIVERS = acn_fcff.load_drivers()
PARAMS = acn_sleeve.load_inputs()[3]


@pytest.fixture(scope="module")
def recon():
    return checks.premium_reconciliations(DRIVERS)


# ---- (1) contradiction ----------------------------------------------------------------------
def test_equity_premium_contradiction_is_detected_and_measured():
    c = checks.equity_premium_consistency(DRIVERS, PARAMS)
    assert c["status"] == "CONTRADICTION"
    assert c["corporate_ke"] == pytest.approx(0.0511 + 1.09 * 0.05)
    assert c["mandate_equity_return"] == pytest.approx(0.0526 + 0.035)
    assert c["gap"] == pytest.approx(0.0180, abs=1e-9)                # 1.80 points
    assert c["corporate_rf"] != c["mandate_yield"]                     # 5.11% (Sep 23) vs 5.26% (Sep 29)


def test_check_reports_consistent_when_the_components_agree():
    """The check is not always-on: give the DCF the mandate's yield and an ERP that makes Ke match."""
    d = copy.deepcopy(DRIVERS)
    d["capital"]["risk_free_rate"]["value"] = PARAMS["yield_10y"]
    d["capital"]["equity_risk_premium"]["value"] = PARAMS["equity_premium"] / d["capital"]["beta"]["value"]
    assert checks.equity_premium_consistency(d, PARAMS)["status"] == "consistent"


def test_as_built_system_holds_no_acn(recon):
    assert recon["as_built"]["weights"] == {"low": 0.0, "base": 0.0, "high": 0.0}


def test_the_contradiction_is_decision_relevant(recon):
    """Either reconciliation puts ACN into the portfolio, so the as-built 'hold none' answer rests
    on which component's equity premium is right. The system cannot establish that by itself."""
    assert recon["call_changes"] == {"mandate_uses_ke": True, "dcf_uses_mandate": True}
    assert recon["mandate_uses_ke"]["weights"]["high"] > 0
    aligned = recon["dcf_uses_mandate"]
    assert all(v > DRIVERS["market"]["price"] for v in aligned["values"].values())   # every case above $229.68
    assert all(w > 0 for w in aligned["weights"].values())


def test_reconciliation_moves_value_in_the_expected_direction(recon):
    """A lower risk-free rate and premium lower the WACC and raise every value."""
    for c in acn_fcff.CASES:
        assert recon["dcf_uses_mandate"]["values"][c] > recon["as_built"]["values"][c]
    assert recon["dcf_uses_mandate"]["wacc"] < acn_fcff.wacc(DRIVERS, acn_fcff.load_opening())


# ---- (2) shared input: the price --------------------------------------------------------------
def test_shared_price_is_the_same_on_both_sides():
    res = integration.run(DRIVERS)
    assert res["valuation"]["price"] == DRIVERS["market"]["price"]
    assert res["decision"]["mixed_time"]["price_date"] == DRIVERS["market"]["price_date"]


@pytest.mark.parametrize("price_date", ["2026-09-30", "2026-10-15"])
def test_price_dated_before_the_10k_was_public_is_refused(price_date):
    d = copy.deepcopy(DRIVERS)
    d["market"]["price_date"] = price_date
    with pytest.raises(ValueError, match="Look-ahead"):
        integration.run(d)


@pytest.mark.parametrize("price", [0.0, -229.68, None, "229.68"])
def test_bad_shared_price_is_refused(price):
    d = copy.deepcopy(DRIVERS)
    d["market"]["price"] = price
    with pytest.raises(ValueError, match="Shared input failed"):
        integration.run(d)


def test_price_on_the_filing_day_is_accepted():
    assert checks.shared_price_problems(DRIVERS) == []          # 2026-10-16 = 10-K filing date
