"""Edition B five-year FCFF DCF for Accenture plc (NYSE: ACN), FY2027E-FY2031E.

RECONSTRUCTION, disclosed as a repair. The original Edition B model (ACN_EditionB_fcff.py)
was never committed to github.com/BrandonOganovich19/FIN43900-Project-1 and is not on disk.
This file rebuilds it from:
  - the Lab 10 three-statement engine, accenture_proforma.py, copied UNCHANGED from that
    repository (commit 8e39171) and driven here by swapping its inputs, never by editing it;
  - the FY2026 Form 10-K opening balance sheet (data/acn_fy2026_10k.json);
  - the drivers stated in ACN-EditionB.md (data/acn_editionb_drivers.json). Four conventions
    the memo does not state are inferred from Lab 10 and marked "inferred" in that file.
It must reproduce every number the memo prints; tests/test_acn_fcff.py checks that.

USD millions except per-share values. Fiscal years end August 31.
FCFF = EBIT x (1 - tax) + depreciation - capex - change in receivables + change in deferred revenue.

Run:  python -m app.corporate.acn_fcff         (writes results/acn_fcff_output.txt)

AI use: rebuilt with Claude (Anthropic, Claude Code) as a coding assistant; the drivers, the
call and the analysis are Brandon Oganovich's. Education only, not investment advice.
"""
from __future__ import annotations

import copy
import json
from contextlib import contextmanager
from math import isfinite
from pathlib import Path

from app.corporate import accenture_proforma as lab10

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
RESULTS = ROOT / "results"
TENK_FILE = DATA / "acn_fy2026_10k.json"
DRIVERS_FILE = DATA / "acn_editionb_drivers.json"
YEARS = list(range(2027, 2032))
CASES = ("low", "base", "high")


# ------------------------------------------------------------------ inputs
def load_opening(path: Path = TENK_FILE) -> dict:
    """FY2026 10-K figures -> opening balance sheet (USD millions), bridge items and shares.

    Refuses to continue if the 10-K's own totals do not tie (assets = liabilities +
    redeemable NCI + total equity) or if the opening sheet built from them does not balance.
    """
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    bs, inc, sh = raw["balance_sheet"], raw["income_statement"], raw["shares"]
    k = 1_000.0  # thousands -> millions
    total_liabilities = (bs["total_current_liabilities"] + bs["total_noncurrent_liabilities"]) / k
    total_equity = (bs["total_accenture_plc_shareholders_equity"] + bs["noncontrolling_interests"]) / k
    redeemable_nci = bs["redeemable_noncontrolling_interests"] / k
    total_assets = bs["total_assets"] / k
    tie = total_assets - total_liabilities - redeemable_nci - total_equity
    if abs(tie) >= 0.001:
        raise ValueError(f"10-K balance sheet does not tie: gap {tie:.3f}M")

    cash = (bs["cash_and_cash_equivalents"] + bs["short_term_investments"]) / k
    receivables = bs["receivables_and_contract_assets_current"] / k
    ppe = bs["property_and_equipment_net"] / k
    deferred = bs["deferred_revenues_current"] / k
    debt = (bs["current_portion_long_term_debt_and_bank_borrowings"] + bs["long_term_debt"]) / k
    revenue = inc["revenues"] / k
    opening = {
        "revenue": revenue,
        "cash": cash,
        "receivables": receivables,
        "ppe": ppe,
        "other_assets": total_assets - cash - receivables - ppe,
        "deferred_revenue": deferred,
        "debt": debt,
        "revolver": 0.0,
        # Redeemable NCI sits outside equity in the 10-K; carried with other liabilities
        # here so the engine's assets = liabilities + equity identity holds.
        "other_liabilities": total_liabilities + redeemable_nci - deferred - debt,
        "equity": total_equity,
    }
    shares = (sh["class_a_issued"] - sh["class_a_treasury"] + sh["class_x_issued"]) / 1e6
    return {
        "opening": opening,
        "bridge": {
            "debt": debt,
            "cash": cash,
            "investments": bs["investments_noncurrent"] / k,
            "nci": (bs["noncontrolling_interests"] + bs["redeemable_noncontrolling_interests"]) / k,
        },
        "shares": shares,
        "receivable_days": receivables / revenue * 365,
        "deferred_revenue_ratio": deferred / receivables,
        "gross_margin_fy2026": (inc["revenues"] - inc["cost_of_services"]) / inc["revenues"],
        "source": raw["source"],
        "as_of": raw["balance_sheet_as_of"],
    }


def load_drivers(path: Path = DRIVERS_FILE) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _v(item):
    """Driver rows are stored as {"value": x, "basis": ...}; return x."""
    return item["value"] if isinstance(item, dict) else item


def cost_of_equity(drivers: dict) -> float:
    c = drivers["capital"]
    return _v(c["risk_free_rate"]) + _v(c["beta"]) * _v(c["equity_risk_premium"])


def wacc(drivers: dict, base: dict, price: float | None = None) -> float:
    """Market-value weights: equity = price x shares, debt at book."""
    c = drivers["capital"]
    tax = _v(drivers["operating"]["tax_rate"])
    price = drivers["market"]["price"] if price is None else price
    equity = price * base["shares"]
    debt = base["bridge"]["debt"]
    we = equity / (equity + debt)
    return we * cost_of_equity(drivers) + (1 - we) * _v(c["pre_tax_cost_of_debt"]) * (1 - tax)


# ------------------------------------------------------------------ engine
@contextmanager
def _engine_inputs(opening: dict, assumptions: dict):
    """Temporarily point the unchanged Lab 10 engine at new inputs, then restore it."""
    saved = (lab10.OPENING, lab10.ASSUMPTIONS, lab10.YEARS, lab10.LABELS)
    lab10.OPENING = copy.deepcopy(opening)
    lab10.ASSUMPTIONS = copy.deepcopy(assumptions)
    lab10.YEARS = list(YEARS)
    lab10.LABELS = [f"FY{y}E" for y in YEARS]
    try:
        yield lab10
    finally:
        lab10.OPENING, lab10.ASSUMPTIONS, lab10.YEARS, lab10.LABELS = saved


def _base_sga_ratio(drivers: dict, base: dict) -> float:
    """FY2027 SG&A / gross profit that makes the BASE case operating margin equal the target."""
    op = drivers["operating"]
    b = drivers["cases"]["base"]
    revenue = base["opening"]["revenue"] * (1 + b["growth"][0])
    gross_profit = revenue * b["gross_margin"][0]
    depreciation = base["opening"]["ppe"] * _v(op["depreciation_ratio"])
    target = _v(op["fy2027_operating_margin_base"])
    return (gross_profit - depreciation - target * revenue) / gross_profit


def assumptions_for(case: dict, drivers: dict, base: dict) -> dict:
    """Lab 10 ASSUMPTIONS dict for one case. SG&A ratios are calibrated once, on the base
    case, and held in every case (so a case's gross margin or optimization cost flows
    through to operating income)."""
    op, cap, fin = drivers["operating"], drivers["capital"], drivers["financing_for_balance_checks_only"]
    sga0 = _base_sga_ratio(drivers, base)
    step = _v(op["sga_ratio_step_per_year"])
    n = len(YEARS)
    return {
        "growth": list(case["growth"]),
        "gross_margin": list(case["gross_margin"]),
        "sga_ratio": [sga0 + step * i for i in range(n)],
        "depreciation_ratio": [_v(op["depreciation_ratio"])] * n,
        "impairment": [0.0] * n,
        "business_optimization": list(case["business_optimization"]),
        "capex_ratio": [_v(op["capex_ratio"])] * n,
        "receivable_days": [base["receivable_days"]] * n,
        "deferred_revenue_ratio": [base["deferred_revenue_ratio"]] * n,
        "debt_repayment": list(fin["debt_repayment"]),
        "dividends": list(fin["dividends"]),
        "buyback": list(fin["buyback"]),
        "tax_rate": [_v(op["tax_rate"])] * n,
        "deferred_revenue_rate": [0.0] * n,
        "debt_rate": [fin["debt_rate"]] * n,
        "revolver_rate": [fin["revolver_rate"]] * n,
        "cash_yield": [fin["cash_yield"]] * n,
        "other_wc_rate": 0.0,
        "minimum_cash": fin["minimum_cash"],
        "risk_free_rate": _v(cap["risk_free_rate"]),
        "beta": _v(cap["beta"]),
        "equity_risk_premium": _v(cap["equity_risk_premium"]),
        "terminal_growth": _v(cap["terminal_growth"]),
        "nci_share": fin["nci_share"],
        "share_count": base["shares"],
        "market_price": drivers["market"]["price"],
    }


def project_case(case: dict, drivers: dict, base: dict) -> list[dict]:
    """Run the Lab 10 engine for FY2027E-FY2031E and add FCFF to each row.
    Raises if any year fails the engine's balance or minimum-cash checks."""
    with _engine_inputs(base["opening"], assumptions_for(case, drivers, base)) as eng:
        rows = eng.project()
        eng.assert_balanced(rows)
    tax = _v(drivers["operating"]["tax_rate"])
    for r in rows:
        r["nopat"] = r["operating_income"] * (1 - tax)
        r["fcff"] = (r["nopat"] + r["depreciation"] - r["capex"]
                     - r["change_receivables"] + r["change_deferred_revenue"])
    return rows


def value_fcff(rows: list[dict], base: dict, discount_rate: float, terminal_growth: float) -> dict:
    """Discount FCFF at the WACC (end-of-year), Gordon terminal value, enterprise-to-equity bridge."""
    if not (isfinite(discount_rate) and isfinite(terminal_growth)):
        raise ValueError("Discount rate and terminal growth must be finite.")
    if terminal_growth >= discount_rate:
        raise ValueError(f"Terminal growth {terminal_growth:.2%} must be below WACC {discount_rate:.2%}.")
    if rows[-1]["fcff"] <= 0:
        raise ValueError("Final-year FCFF is not positive; a Gordon terminal value is not defined.")
    pv_fcff = sum(r["fcff"] / (1 + discount_rate) ** (i + 1) for i, r in enumerate(rows))
    terminal_value = rows[-1]["fcff"] * (1 + terminal_growth) / (discount_rate - terminal_growth)
    pv_terminal = terminal_value / (1 + discount_rate) ** len(rows)
    ev = pv_fcff + pv_terminal
    b = base["bridge"]
    equity = ev - b["debt"] + b["cash"] + b["investments"] - b["nci"]
    return {
        "wacc": discount_rate, "terminal_growth": terminal_growth,
        "pv_fcff": pv_fcff, "terminal_value": terminal_value, "pv_terminal": pv_terminal,
        "enterprise_value": ev, "terminal_share": pv_terminal / ev,
        "debt": b["debt"], "cash": b["cash"], "investments": b["investments"], "nci": b["nci"],
        "equity_value": equity, "shares": base["shares"], "per_share": equity / base["shares"],
    }


def value_case(name: str, drivers: dict | None = None, base: dict | None = None,
               discount_rate: float | None = None, terminal_growth: float | None = None) -> dict:
    drivers = drivers or load_drivers()
    base = base or load_opening()
    rows = project_case(drivers["cases"][name], drivers, base)
    w = wacc(drivers, base) if discount_rate is None else discount_rate
    g = _v(drivers["capital"]["terminal_growth"]) if terminal_growth is None else terminal_growth
    out = value_fcff(rows, base, w, g)
    out["rows"] = rows
    return out


def valuation_range(drivers: dict | None = None, base: dict | None = None) -> dict:
    """THE CORPORATE OUTPUT handed to the investment side: low / base / high value per share,
    with the valuation date, price and price date it must be compared against."""
    drivers = drivers or load_drivers()
    base = base or load_opening()
    values = {c: value_case(c, drivers, base)["per_share"] for c in CASES}
    if not values["low"] <= values["base"] <= values["high"]:
        raise ValueError(f"Valuation cases out of order: {values}")
    return {
        "low": values["low"], "base": values["base"], "high": values["high"],
        "valuation_date": drivers["valuation_date"],
        "price": drivers["market"]["price"], "price_date": drivers["market"]["price_date"],
        "currency": "USD per share", "method": "Five-year FCFF DCF (Edition B, reconstructed)",
    }


def wacc_grid(drivers: dict | None = None, base: dict | None = None) -> dict:
    drivers = drivers or load_drivers()
    base = base or load_opening()
    spec = drivers["memo_checkpoints"]["grid"]
    rows = project_case(drivers["cases"]["base"], drivers, base)
    w0 = wacc(drivers, base)
    values = [[value_fcff(rows, base, w0 + dw, g)["per_share"] for g in spec["terminal_growth"]]
              for dw in spec["wacc_offsets"]]
    return {"wacc": [w0 + dw for dw in spec["wacc_offsets"]], "terminal_growth": spec["terminal_growth"],
            "values": values}


def reverse_dcf_growth(target_price: float | None = None, drivers: dict | None = None,
                       base: dict | None = None, lo: float = -0.05, hi: float = 0.15) -> float:
    """Constant FY2027-FY2031 revenue growth (everything else at base) that values ACN at the price."""
    drivers = drivers or load_drivers()
    base = base or load_opening()
    target = drivers["market"]["price"] if target_price is None else target_price
    w = wacc(drivers, base)
    g = _v(drivers["capital"]["terminal_growth"])
    case = copy.deepcopy(drivers["cases"]["base"])

    def price_at(growth):
        case["growth"] = [growth] * len(YEARS)
        return value_fcff(project_case(case, drivers, base), base, w, g)["per_share"]

    if not price_at(lo) <= target <= price_at(hi):
        raise ValueError(f"Target ${target:.2f} is outside the growth search range.")
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if price_at(mid) < target else (lo, mid)
    return (lo + hi) / 2


# ------------------------------------------------------------------ report
def report() -> str:
    drivers, base = load_drivers(), load_opening()
    o, b = base["opening"], base["bridge"]
    out = [
        "ACCENTURE PLC (NYSE: ACN) - EDITION B FCFF DCF (RECONSTRUCTED)",
        "USD millions except per share. Fiscal years end Aug 31. Education only, not investment advice.",
        f"Opening balance sheet: FY2026 10-K at {base['as_of']} (accession {base['source']['accession']})",
        f"Valuation date {drivers['valuation_date']}; price ${drivers['market']['price']:.2f} on {drivers['market']['price_date']}",
        "",
        "OPENING (from data/acn_fy2026_10k.json)",
        f"  Revenue FY2026          {o['revenue']:>12,.1f}",
        f"  Receivables             {o['receivables']:>12,.1f}   = {base['receivable_days']:.1f} days of revenue",
        f"  Deferred revenue (cur.) {o['deferred_revenue']:>12,.1f}   = {base['deferred_revenue_ratio']:.1%} of receivables",
        f"  PP&E, net               {o['ppe']:>12,.1f}",
        f"  Gross margin FY2026     {base['gross_margin_fy2026']:>12.2%}",
        f"  Shares (basic, M)       {base['shares']:>12.4f}",
        "",
    ]
    base_val = None
    for name in CASES:
        v = value_case(name, drivers, base)
        rows = v["rows"]
        if name == "base":
            base_val = v
            out.append("BASE CASE PROJECTION")
            out.append(f"  {'':<26}" + "".join(f"{'FY' + str(r['year']) + 'E':>11}" for r in rows))
            for label, key in [("Revenue", "revenue"), ("Operating income (EBIT)", "operating_income"),
                               ("NOPAT", "nopat"), ("Depreciation", "depreciation"), ("Capex", "capex"),
                               ("Change in receivables", "change_receivables"),
                               ("Change in deferred revenue", "change_deferred_revenue"), ("FCFF", "fcff"),
                               ("Balance gap (A-L-E)", "balance_gap")]:
                out.append(f"  {label:<26}" + "".join(f"{r[key]:>11,.1f}" for r in rows))
            out.append("  Operating margin          " + "".join(f"{r['operating_income'] / r['revenue']:>11.2%}" for r in rows))
            out.append("")
    v = base_val
    out += [
        f"BRIDGE (base)  WACC {v['wacc']:.4%}  terminal growth {v['terminal_growth']:.1%}",
        f"  PV of FY27-31 FCFF      {v['pv_fcff']:>12,.1f}",
        f"  PV of terminal value    {v['pv_terminal']:>12,.1f}   ({v['terminal_share']:.1%} of EV)",
        f"  Enterprise value        {v['enterprise_value']:>12,.1f}",
        f"  - Debt                  {-v['debt']:>12,.1f}",
        f"  + Cash and ST invest.   {v['cash']:>12,.1f}",
        f"  + Non-current invest.   {v['investments']:>12,.1f}",
        f"  - NCI (incl. redeemable){-v['nci']:>12,.1f}",
        f"  Equity value            {v['equity_value']:>12,.1f}",
        f"  Value per share         {v['per_share']:>12,.2f}",
        "",
        "CASES (value per share)",
    ]
    rng = valuation_range(drivers, base)
    for name in CASES:
        out.append(f"  {name:<5} ${rng[name]:,.2f}   {drivers['cases'][name]['cause']}")
    grid = wacc_grid(drivers, base)
    out += ["", "WACC x TERMINAL GROWTH (base)", "  WACC \\ g " + "".join(f"{g:>10.1%}" for g in grid["terminal_growth"])]
    for w, row in zip(grid["wacc"], grid["values"]):
        out.append(f"  {w:>8.2%} " + "".join(f"{x:>10,.2f}" for x in row))
    try:
        value_fcff(base_val["rows"], base, 0.03, 0.03)
        out.append("  Terminal growth = WACC: NOT BLOCKED -> FAIL")
    except ValueError:
        out.append("  Terminal growth = WACC: BLOCKED -> PASS")
    out += ["", f"REVERSE DCF: growth needed at ${drivers['market']['price']:.2f} = {reverse_dcf_growth(drivers=drivers, base=base):.2%} a year, FY2027-FY2031"]
    return "\n".join(out) + "\n"


def main():
    text = report()
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "acn_fcff_output.txt").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
