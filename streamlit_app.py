"""Integrated Financial Analysis System: ACN valuation -> retirement mandate.

Start:  streamlit run streamlit_app.py
"""
import copy
import json
import os

import pandas as pd
import streamlit as st

from app import checks, integration
from app.ai import genai_client, guidance
from app.corporate import acn_fcff
from app.investment import acn_sleeve

st.set_page_config(page_title="ACN valuation -> retirement mandate", layout="wide")

st.title("Should the retirement mandate hold Accenture (ACN)?")
st.markdown(
    "**AI use:** I used Claude Code to help build and test the system and draft documents, and ChatGPT/Codex to help "
    "review the repository and revise the written analysis. Inside the system, Purdue GenAI Studio’s "
    f"`{genai_client.MODEL}` extracts Accenture’s FY2027 guidance from its earnings release. A guard checks the "
    "extracted information before it can affect the valuation.  \n"
    "**Ownership and purpose:** The analysis and final decisions are mine, Brandon Oganovich. This project is for "
    "education, not investment advice. The retirement client is fictional."
)


@st.cache_data(show_spinner="Running the valuation and the mandate...")
def run(price: float, drivers_json: str):
    drivers = json.loads(drivers_json)
    drivers["market"]["price"] = price          # WACC market weights use the same price
    result = integration.run(drivers)
    result["decision"].pop("sleeve")             # not serialisable for the cache; not displayed
    return result


@st.cache_data(show_spinner="Running the cross-component checks...")
def cross_checks(price: float, drivers_json: str):
    drivers = json.loads(drivers_json)
    drivers["market"]["price"] = price
    return checks.cross_component_checks(drivers)


@st.cache_data(ttl=600, show_spinner=False)
def model_status(key_present: bool) -> tuple[str, str]:
    """Startup check of the key and model. Cached for 10 minutes so reruns do not spend requests."""
    if not key_present:
        return "warning", "GENAI_API_KEY is not set: AI mode 'live' is unavailable; 'off', 'cached' and 'manual' work."
    try:
        genai_client.check_model_access()
        return "success", f"GenAI Studio key accepted; {genai_client.MODEL} is available."
    except genai_client.GenAIError as exc:
        return "error", str(exc)


human_drivers = acn_fcff.load_drivers()

with st.sidebar:
    st.header("AI component")
    level, msg = model_status(bool(os.environ.get(genai_client.KEY_ENV, "").strip()))
    getattr(st, level)(msg)
    mode = st.radio("AI mode", guidance.MODES, index=0, horizontal=True,
                    help="off: human-verified drivers only. cached: the last guarded live extraction. "
                         "live: call GenAI Studio now. manual: paste a reply to the saved prompt.")
    manual_reply = None
    if mode == "live":
        if st.button("Run the AI extraction now", type="primary"):
            st.session_state["live"] = guidance.resolve_drivers("live", human_drivers)
        ai = st.session_state.get("live") or {**guidance.resolve_drivers("off", human_drivers),
                                              "fallback_reason": "Press the button to call GenAI Studio."}
    elif mode == "manual":
        guidance.write_manual_prompt()
        st.download_button("Download the exact prompt", guidance.MANUAL_PROMPT_FILE.read_text(encoding="utf-8"),
                           file_name="manual_prompt.txt")
        manual_reply = st.text_area("Paste the model's reply", height=160)
        ai = guidance.resolve_drivers("manual", human_drivers, manual_reply=manual_reply)
    else:
        ai = guidance.resolve_drivers(mode, human_drivers)

    st.header("What-if")
    price = st.number_input("ACN price (USD)", min_value=50.0, max_value=500.0, value=229.68, step=1.0,
                            help="Edition B price: $229.68, close on 2026-10-16. Changing it re-runs both components.")
    st.caption("Mandate: Project 2 near-retiree, growth first. ACN capped at 8% (Lab 13 issuer limit).")

try:
    result = run(float(price), json.dumps(ai["drivers"]))
except (ValueError, FileNotFoundError) as exc:
    st.error(f"The system stopped instead of guessing: {exc}")
    st.stop()

st.subheader("0. Drivers used in this run")
if ai["fallback_reason"] and ai["derivation"] is None:
    guard_failed = ai["record"] is not None
    (st.error if guard_failed or mode == "cached" else st.info)(
        f"Using human-verified drivers (AI off for this run). {ai['fallback_reason']}")
elif ai["fallback_reason"]:
    st.warning(ai["fallback_reason"])
st.markdown(f"**Source of the FY2027 drivers:** {ai['source']}.")
if ai["record"]:
    rec = ai["record"]
    if rec.get("saved_to"):
        verdict = ("every field passed" if rec["guard"]["ok"] else
                   "some fields passed (field-level fallback)" if rec["guard"].get("usable") else "FAILED")
        st.success(f"Saved as evidence: {rec['saved_to']} (guard: {verdict}).")
    with st.expander("AI extraction: guard result, quotes and comparison with the human-verified drivers",
                     expanded=not rec["guard"]["ok"]):
        st.caption(f"Model {rec['model']}; {rec['origin']}; interaction {rec['interaction_utc']}; "
                   f"prompt {rec['prompt_version']} (sha256 {rec['prompt_sha256'][:12]}...); "
                   f"source {rec['source']['document']}, filed {rec['source']['filed']}.")
        for e in rec["guard"]["errors"]:
            st.error(e)
        for w in rec["guard"]["warnings"]:
            st.warning(w)
        if rec["parsed"]:
            st.dataframe(pd.DataFrame([{"Field": f, "Values": json.dumps({k: v for k, v in (item or {}).items()
                                                                           if k not in ("quote",)}),
                                        "Quote (checked verbatim in the filing)": (item or {}).get("quote")}
                                       for f, item in rec["parsed"].items() if f != "fiscal_year"]),
                         hide_index=True, width="stretch")
        if ai["comparison"]:
            st.dataframe(pd.DataFrame([{"Driver": r["driver"], "Used in this run": f"{r['used']:.2%}",
                                        "Came from": r["source"], "Human-verified": f"{r['human']:.2%}",
                                        "Same as human?": "yes" if r["match"] else "DIFFERENT"}
                                       for r in ai["comparison"]]),
                         hide_index=True, width="stretch")
            der = ai["derivation"]
            st.caption(f"{der['formula']}; inorganic {der['inorganic_pct'][0]:g}%-{der['inorganic_pct'][1]:g}% "
                       f"(human-verified, from the earnings call; not in the release); FX {der['fx_pct']:g}%. "
                       f"Guided capex \\${der['capex_guide_usd_m']:,.0f}M is shown only: {der['not_wired']}")

v, d = result["valuation"], result["decision"]
mt = d["mixed_time"]

st.warning(f"Mixed-time inputs: risk data end {mt['risk_window_end']}; valuation date {mt['valuation_date']}; "
           f"price date {mt['price_date'] if price == 229.68 else 'what-if (not a market price)'}.")

st.subheader("1. Corporate component: Edition B FCFF DCF")
st.dataframe(pd.DataFrame({
    "Case": ["Low", "Base", "High"],
    "Value per share": [f"${v['low']:.2f}", f"${v['base']:.2f}", f"${v['high']:.2f}"],
    "Value vs price": [f"{v[c] / v['price'] - 1:+.1%}" for c in ("low", "base", "high")],
}), hide_index=True, width="stretch")
st.caption(f"Valuation date {v['valuation_date']}. Code: app/corporate/acn_fcff.py, valuation_range().")

st.info(f"**Handoff ↓** Value per share (low \\${v['low']:.2f} / base \\${v['base']:.2f} / high \\${v['high']:.2f}), "
        f"valuation date {v['valuation_date']}, price \\${v['price']:.2f} pass to the mandate. "
        "Code: app/integration.py, run().")

st.subheader("2. Investment component: ACN sleeve in the retirement mandate")
st.dataframe(pd.DataFrame([{
    "Case": r["case"].title(),
    "ACN expected return": f"{r['acn_expected_return']:.2%}",
    "ACN weight chosen": f"{r['acn_weight']:.0%}",
    "Portfolio expected return": f"{r['portfolio_return']:.2%}",
    "Entry price": ("none" if r["entry_price"] is None
                    else "qualifies at this price" if r["entry_price"] >= v["price"]
                    else f"${r['entry_price']:.2f}"),
} for r in d["rows"]]), hide_index=True, width="stretch")
st.caption("Code: app/investment/acn_sleeve.py, evaluate(). Entry price = highest price at which the "
           "mandate gives ACN a positive weight, re-valuing ACN at each price (the WACC uses market weights).")

st.subheader("How ACN's expected return is built")
sig = d["signal"]
st.markdown(
    f"- Mandate equity return **{d['mandate_equity_return']:.2%}** = 10-year yield {sig['value_pct']:.2f}% "
    f"(observed {sig['observation_date']}) + {d['params']['equity_premium']:.1%} premium, the same return every stock fund gets.\n"
    f"- Plus the value gap closed over {acn_sleeve.CONVERGENCE_YEARS} years: (value / price)^(1/{acn_sleeve.CONVERGENCE_YEARS}) - 1.\n"
    f"- The dividend yield ({d['dividend_yield_shown']:.2%}) is already inside the equity total return, so it is not added.\n"
    f"- ACN volatility {d['acn_vol']:.1%}, correlation with VTI {d['acn_corr_vti']:.2f}, "
    f"from {d['risk_window'][2]} monthly returns ({d['risk_window'][0]} to {d['risk_window'][1]})."
)
w0 = d["without_acn"]
st.caption(f"Without ACN (the Project 2 answer on this grid): expected return {w0['net_return']:.2%}, "
           f"bad-year loss {w0['loss']:.2%}.")

st.subheader("3. Cross-component checks")
cc = cross_checks(float(price), json.dumps(ai["drivers"]))
pc = cc["premium"]
if pc["status"] == "CONTRADICTION":
    st.error(f"**Contradiction: equity premium.** The DCF prices ACN's equity at Ke = {pc['corporate_rf']:.2%} + "
             f"{pc['beta']:g} × {pc['corporate_erp']:.1%} = **{pc['corporate_ke']:.2%}**; the mandate credits every stock "
             f"with {pc['mandate_yield']:.2%} + {pc['mandate_premium']:.1%} = **{pc['mandate_equity_return']:.2%}**. "
             f"Gap {pc['gap'] * 100:+.2f} points. Code: app/checks.py.")
else:
    st.success(f"Equity premium consistent: Ke {pc['corporate_ke']:.2%} vs mandate {pc['mandate_equity_return']:.2%}.")
rc = cc["reconciliations"]
labels = {"as_built": "As built (each component keeps its own premium)",
          "mandate_uses_ke": "Mandate uses the DCF's Ke for ACN",
          "dcf_uses_mandate": "DCF uses the mandate's yield and premium"}
st.dataframe(pd.DataFrame([{
    "Reconciliation": labels[k],
    "Value low / base / high": " / ".join(f"${rc[k]['values'][c]:.2f}" for c in ("low", "base", "high")),
    "ACN weight low / base / high": " / ".join(f"{rc[k]['weights'][c]:.0%}" for c in ("low", "base", "high")),
    "Changes the hold/no-hold answer?": "—" if k == "as_built" else ("YES" if rc["call_changes"][k] else "no"),
} for k in labels]), hide_index=True, width="stretch")
st.caption("The system does not choose between the two premiums; that is the analyst's judgment (decision memo). "
           f"Shared input (ACN price) check: {'OK' if not cc['price'] else '; '.join(cc['price'])}.")

st.subheader("Recommendation")
st.markdown("[Scaffold. Brandon writes the two-part recommendation (action with conditions; approve / revise / "
            "defer / reject the system for decision use), what the system cannot establish, and the reversal "
            "triggers.]")
