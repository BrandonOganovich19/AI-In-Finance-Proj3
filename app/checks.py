"""Cross-component checks: where the corporate and investment components disagree, or share an input.

1. CONTRADICTION: equity premium.
   The DCF discounts ACN's equity at Ke = risk-free + beta x ERP = 5.11% + 1.09 x 5.0% = 10.56%,
   so at a price equal to its value ACN is priced to return 10.56% a year. The mandate gives every
   stock, ACN included, 10-yr yield + 3.5% = 8.76%. The two components hold different views of the
   same quantity. This module measures the gap and re-runs the decision under each reconciliation;
   it does NOT choose one (that is the analyst's judgment).

2. SHARED INPUT: the ACN price.
   Both components use the same price: the DCF's WACC weights and the mandate's value-gap return.
   The price must be positive and dated on or after the day the 10-K behind the valuation became
   public (2026-10-16); an earlier price would be valued on information not yet public.
   app.integration.run() refuses such a price (shared_price_problems()).

AI use: written with Claude (Anthropic, Claude Code). Education, not investment advice.
"""
from __future__ import annotations

import copy
from datetime import date

from app.corporate import acn_fcff
from app.investment import acn_sleeve

PREMIUM_TOLERANCE = 0.0025      # 25 bps: below this the two views are treated as consistent


def shared_price_problems(valuation_or_drivers: dict, tenk_filed: str | None = None) -> list[str]:
    """Problems with the price both components use. Empty list = OK."""
    m = valuation_or_drivers.get("market", valuation_or_drivers)
    price, price_date = m.get("price"), m.get("price_date")
    filed = tenk_filed or acn_fcff.load_opening()["source"]["filed"]
    problems = []
    if not isinstance(price, (int, float)) or isinstance(price, bool) or not price > 0:
        problems.append(f"ACN price must be a positive number; got {price!r}.")
    try:
        if date.fromisoformat(str(price_date)) < date.fromisoformat(filed):
            problems.append(f"Look-ahead: the price is dated {price_date}, before the 10-K used for the "
                            f"valuation was public ({filed}).")
    except ValueError:
        problems.append(f"ACN price date {price_date!r} is not an ISO date (YYYY-MM-DD).")
    return problems


def equity_premium_consistency(drivers: dict, params: dict) -> dict:
    """Corporate required return on ACN equity vs the mandate's expected equity return."""
    ke = acn_fcff.cost_of_equity(drivers)
    mandate = acn_sleeve.mandate_equity_return(params)
    cap = drivers["capital"]
    gap = ke - mandate
    return {
        "corporate_ke": ke, "mandate_equity_return": mandate, "gap": gap,
        "corporate_rf": cap["risk_free_rate"]["value"], "mandate_yield": params["yield_10y"],
        "corporate_erp": cap["equity_risk_premium"]["value"], "beta": cap["beta"]["value"],
        "mandate_premium": params["equity_premium"],
        "status": "CONTRADICTION" if abs(gap) > PREMIUM_TOLERANCE else "consistent",
    }


def premium_reconciliations(drivers: dict) -> dict:
    """Re-run the decision under each way of removing the contradiction.

    as_built       : each component keeps its own premium (the current system)
    mandate_uses_ke: ACN's expected return = DCF Ke + value gap (the DCF's view, in the mandate)
    dcf_uses_mandate: the DCF uses the mandate's 10-yr yield and equity premium
    """
    prices, acn, _, p = acn_sleeve.load_inputs()
    sleeve = acn_sleeve.build_sleeve(prices, acn, p)
    base = acn_fcff.load_opening()
    price = drivers["market"]["price"]
    ke = acn_fcff.cost_of_equity(drivers)
    out = {}

    def weights(values, mu_of):
        return {c: acn_sleeve.choose(sleeve, mu_of(values[c]))["acn_weight"] for c in acn_fcff.CASES}

    built = acn_fcff.valuation_range(drivers, base)
    gap_ret = lambda v: (v / price) ** (1 / acn_sleeve.CONVERGENCE_YEARS) - 1
    out["as_built"] = {"values": {c: built[c] for c in acn_fcff.CASES},
                       "weights": weights(built, lambda v: acn_sleeve.mandate_equity_return(p) + gap_ret(v))}
    out["mandate_uses_ke"] = {"values": {c: built[c] for c in acn_fcff.CASES},
                              "weights": weights(built, lambda v: ke + gap_ret(v))}
    d2 = copy.deepcopy(drivers)
    d2["capital"]["risk_free_rate"]["value"] = p["yield_10y"]
    d2["capital"]["equity_risk_premium"]["value"] = p["equity_premium"]
    aligned = acn_fcff.valuation_range(d2, base)
    out["dcf_uses_mandate"] = {"values": {c: aligned[c] for c in acn_fcff.CASES},
                               "weights": weights(aligned, lambda v: acn_sleeve.mandate_equity_return(p) + gap_ret(v)),
                               "wacc": acn_fcff.wacc(d2, base)}
    held = {k: any((w or 0) > 0 for w in r["weights"].values()) for k, r in out.items()}
    out["call_changes"] = {k: held[k] != held["as_built"] for k in ("mandate_uses_ke", "dcf_uses_mandate")}
    return out


def cross_component_checks(drivers: dict) -> dict:
    """Everything the app and the report show about the two components together."""
    _, _, _, p = acn_sleeve.load_inputs()
    return {"price": shared_price_problems(drivers),
            "premium": equity_premium_consistency(drivers, p),
            "reconciliations": premium_reconciliations(drivers)}
