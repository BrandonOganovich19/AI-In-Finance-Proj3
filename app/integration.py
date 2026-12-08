"""The handoff: corporate valuation range -> investment mandate decision on an ACN sleeve.

    app.corporate.acn_fcff.valuation_range()   (Edition B FCFF DCF, low/base/high per share)
              |
              v   MATERIAL INPUT: value per share, its valuation date, the price and price date
    app.investment.acn_sleeve.evaluate()        (Project 2 mandate + ACN sleeve, issuer cap 8%)

Run:  python -m app.integration      (writes results/integration_output.txt)

AI use: written with Claude (Anthropic, Claude Code) as a coding assistant. The analysis and
the decision are Brandon Oganovich's. Education, not investment advice.
"""
from __future__ import annotations

import copy

from app import checks
from app.corporate import acn_fcff
from app.investment import acn_sleeve


def run(drivers: dict | None = None, mandate_overrides: dict | None = None) -> dict:
    drivers = drivers or acn_fcff.load_drivers()
    base = acn_fcff.load_opening()
    problems = checks.shared_price_problems(drivers, base["source"]["filed"])
    if problems:   # the price is shared by both components: refuse rather than mix information sets
        raise ValueError("Shared input failed: " + " ".join(problems))
    valuation = acn_fcff.valuation_range(drivers, base)

    def revalue(case):
        """Value per share at another price: the WACC's market weights move with the price."""
        def at(price):
            d = copy.deepcopy(drivers)
            d["market"]["price"] = price
            return acn_fcff.value_case(case, d, base)["per_share"]
        return at

    decision = acn_sleeve.evaluate(valuation, value_at_price={c: revalue(c) for c in acn_fcff.CASES},
                                   overrides=mandate_overrides)
    return {"valuation": valuation, "decision": decision}


def report(result: dict) -> str:
    v, d = result["valuation"], result["decision"]
    sig, mt = d["signal"], d["mixed_time"]
    start, end, months = d["risk_window"]
    out = [
        "INTEGRATED RUN: ACN VALUATION -> RETIREMENT MANDATE",
        "Education only, not investment advice. The decision is the analyst's, not the system's.",
        "",
        "HANDOFF (corporate -> investment)",
        f"  Value per share  low ${v['low']:.2f}  base ${v['base']:.2f}  high ${v['high']:.2f}  ({v['method']})",
        f"  Valuation date {v['valuation_date']}; ACN price ${v['price']:.2f} on {v['price_date']}",
        "",
        "INVESTMENT SIDE INPUTS",
        f"  Mandate: {acn_sleeve.PRESET}, growth first; ACN capped at {acn_sleeve.ISSUER_CAP:.0%} (Lab 13 issuer limit)",
        f"  10-yr yield {sig['value_pct']:.2f}% (observed {sig['observation_date']}, known on {sig['decision_date']})",
        f"  Mandate equity return {d['mandate_equity_return']:.2%} = yield + {d['params']['equity_premium']:.1%} premium",
        f"  ACN volatility {d['acn_vol']:.1%}; correlation with VTI {d['acn_corr_vti']:.2f}; risk window {start} to {end} ({months} months)",
        f"  Dividend yield (shown, already inside the equity return): {d['dividend_yield_shown']:.2%}",
        f"  MIXED-TIME FLAG: risk data end {mt['risk_window_end']}, price {mt['price_date']}, valuation {mt['valuation_date']}",
        "",
        "ACN SLEEVE BY VALUATION CASE",
        f"  {'case':<5}{'value':>10}{'gap/yr':>9}{'ACN E[r]':>10}{'ACN wt':>8}{'port E[r]':>11}{'entry price':>13}",
    ]
    for r in d["rows"]:
        entry = ("none" if r["entry_price"] is None else "qualifies" if r["entry_price"] >= v["price"]
                 else f"${r['entry_price']:.2f}")
        out.append(f"  {r['case']:<5}{r['value_per_share']:>10.2f}{r['value_gap_return']:>9.2%}"
                   f"{r['acn_expected_return']:>10.2%}{r['acn_weight']:>8.0%}{r['portfolio_return']:>11.2%}{entry:>13}")
    w0 = d["without_acn"]
    out += ["", f"  Without ACN (Project 2 answer on this grid): expected return {w0['net_return']:.2%}, "
                f"bad-year loss {w0['loss']:.2%}",
            "  'entry price' = highest ACN price at which the mandate gives ACN a positive weight, re-valuing ACN",
            "  at each price (the DCF's WACC uses market weights, so the value moves with the price)."]
    return "\n".join(out) + "\n"


def cross_component_report(drivers: dict) -> str:
    cc = checks.cross_component_checks(drivers)
    pc, rc = cc["premium"], cc["reconciliations"]
    labels = {"as_built": "As built (each component keeps its own premium)",
              "mandate_uses_ke": "Mandate uses the DCF's Ke for ACN",
              "dcf_uses_mandate": "DCF uses the mandate's yield and premium"}
    out = ["", "CROSS-COMPONENT CHECKS (app/checks.py; tests/test_cross_component.py)",
           f"  Shared input (ACN price): {'OK' if not cc['price'] else '; '.join(cc['price'])}",
           f"  Equity premium: {pc['status']}. DCF Ke {pc['corporate_ke']:.2%} = {pc['corporate_rf']:.2%} + "
           f"{pc['beta']:g} x {pc['corporate_erp']:.1%}; mandate {pc['mandate_equity_return']:.2%} = "
           f"{pc['mandate_yield']:.2%} + {pc['mandate_premium']:.1%}; gap {pc['gap'] * 100:+.2f} points",
           f"  {'reconciliation':<50}{'value low/base/high':>28}{'ACN weight l/b/h':>20}  answer changes?"]
    for k, label in labels.items():
        vals = " / ".join(f"{rc[k]['values'][c]:.2f}" for c in acn_fcff.CASES)
        wts = " / ".join(f"{rc[k]['weights'][c]:.0%}" for c in acn_fcff.CASES)
        changed = "-" if k == "as_built" else ("YES" if rc["call_changes"][k] else "no")
        out.append(f"  {label:<50}{vals:>28}{wts:>20}  {changed}")
    out.append("  The system does not choose between the two premiums; that is the analyst's judgment.")
    return "\n".join(out) + "\n"


def main():
    """Writes results/integration_output.txt: the visible output (AI off: human-verified drivers)."""
    from datetime import datetime, timezone
    drivers = acn_fcff.load_drivers()
    head = (f"Generated {datetime.now(timezone.utc).isoformat(timespec='seconds')} by python -m app.integration; "
            "drivers: human-verified (AI mode off). AI-on runs give the same drivers (see results/ai/).\n")
    text = head + report(run(drivers)) + cross_component_report(drivers)
    acn_fcff.RESULTS.mkdir(exist_ok=True)
    (acn_fcff.RESULTS / "integration_output.txt").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
