"""Known-answer tests: the reconstructed Edition B FCFF model must reproduce ACN-EditionB.md.

Every expected number below is read from data/acn_editionb_drivers.json -> memo_checkpoints,
which copies the figures printed in the Edition B memo (Oct 18, 2026). A failure means the
reconstruction no longer matches the memo, not that the memo is right.
"""
import copy
import hashlib
from pathlib import Path

import pytest

from app.corporate import acn_fcff as m
from app.corporate import accenture_proforma as lab10

DRIVERS = m.load_drivers()
BASE = m.load_opening()
CHECK = DRIVERS["memo_checkpoints"]


@pytest.fixture(scope="module")
def base_value():
    return m.value_case("base", DRIVERS, BASE)


# ---- opening balance sheet reconciles to the 10-K ------------------------------------
def test_opening_matches_memo_inputs():
    assert BASE["shares"] == pytest.approx(595.833752, abs=1e-6)
    assert round(BASE["receivable_days"], 1) == 80.3          # memo L128
    assert round(BASE["deferred_revenue_ratio"], 3) == 0.384  # memo L128
    assert round(BASE["gross_margin_fy2026"], 4) == 0.3205    # memo L104


def test_opening_refuses_a_10k_that_does_not_tie(tmp_path):
    raw = (m.TENK_FILE).read_text(encoding="utf-8").replace('"total_assets": 73597792', '"total_assets": 73598792')
    bad = tmp_path / "bad.json"
    bad.write_text(raw, encoding="utf-8")
    with pytest.raises(ValueError, match="does not tie"):
        m.load_opening(bad)


# ---- memo checkpoints ------------------------------------------------------------------
def test_wacc_is_memo_wacc(base_value):
    assert round(base_value["wacc"], 4) == CHECK["wacc"]


def test_bridge_matches_memo(base_value):
    for key in ("pv_fcff", "pv_terminal", "enterprise_value", "equity_value"):
        assert round(base_value[key], 1) == CHECK[key], key
    assert round(base_value["terminal_share"], 3) == CHECK["terminal_share"]


def test_bridge_re_adds_exactly(base_value):
    v = base_value
    assert v["enterprise_value"] == pytest.approx(v["pv_fcff"] + v["pv_terminal"], abs=1e-9)
    assert v["equity_value"] == pytest.approx(
        v["enterprise_value"] - v["debt"] + v["cash"] + v["investments"] - v["nci"], abs=1e-9)


@pytest.mark.parametrize("case", m.CASES)
def test_case_values_match_memo(case):
    assert round(m.value_case(case, DRIVERS, BASE)["per_share"], 2) == CHECK["per_share"][case]


def test_wacc_by_growth_grid_matches_memo_all_nine_cells():
    grid = m.wacc_grid(DRIVERS, BASE)
    got = [[round(x, 2) for x in row] for row in grid["values"]]
    assert got == CHECK["grid"]["values"]


def test_reverse_dcf_matches_memo():
    assert round(m.reverse_dcf_growth(drivers=DRIVERS, base=BASE), 4) == CHECK["reverse_dcf_growth"]


# ---- structural checks -----------------------------------------------------------------
@pytest.mark.parametrize("case", m.CASES)
def test_every_year_balances_and_holds_minimum_cash(case):
    rows = m.project_case(DRIVERS["cases"][case], DRIVERS, BASE)
    assert [r["year"] for r in rows] == m.YEARS
    for r in rows:
        assert abs(r["balance_gap"]) < 0.05
        assert r["cash_minimum_met"]


def test_base_fy2027_operating_margin_is_calibrated_to_16_percent(base_value):
    r = base_value["rows"][0]
    assert r["operating_income"] / r["revenue"] == pytest.approx(0.16, abs=1e-12)


def test_value_falls_with_wacc_and_rises_with_terminal_growth():
    grid = m.wacc_grid(DRIVERS, BASE)["values"]
    for row in grid:
        assert row[0] < row[1] < row[2]
    for col in range(3):
        assert grid[0][col] > grid[1][col] > grid[2][col]


def test_terminal_growth_at_or_above_wacc_is_refused(base_value):
    with pytest.raises(ValueError, match="below WACC"):
        m.value_fcff(base_value["rows"], BASE, 0.03, 0.03)


def test_valuation_range_is_ordered_and_dated():
    r = m.valuation_range(DRIVERS, BASE)
    assert r["low"] < r["base"] < r["high"]
    assert r["valuation_date"] == "2026-08-31" and r["price_date"] == "2026-10-16"


# ---- the Lab 10 engine is reused unchanged and is not contaminated ----------------------
def test_engine_inputs_are_restored_after_each_run():
    before = (copy.deepcopy(lab10.OPENING), copy.deepcopy(lab10.ASSUMPTIONS), list(lab10.YEARS))
    m.value_case("low", DRIVERS, BASE)
    assert (lab10.OPENING, lab10.ASSUMPTIONS, lab10.YEARS) == before


def test_lab10_engine_still_gives_its_own_known_answer():
    """Lab 10 on its own inputs still values ACN at $182.00 (Project 1 cold_run step 2)."""
    rows = lab10.project()
    assert round(lab10.value(rows)["per_share"], 2) == 182.00


def test_lab10_engine_file_is_byte_identical_to_project_1():
    path = Path(lab10.__file__)
    text = path.read_bytes().replace(b"\r\n", b"\n")   # ignore Windows line endings
    assert hashlib.sha256(text).hexdigest() == m_lab10_sha()


def m_lab10_sha():
    """SHA-256 (LF line endings) of accenture_proforma.py at Project 1 commit 8e39171."""
    return (Path(__file__).parent / "lab10_engine.sha256").read_text(encoding="utf-8").split()[0]
