"""Tests for the AI component: client safety, the guard, the fallback and the guidance -> drivers map.

No test calls the real API. Replies below are HAND-WRITTEN fixtures that imitate what a model
might return (one correct, several wrong); they are not AI output.
"""
import copy
import json
import re

import pytest

from app import integration
from app.ai import genai_client as gc
from app.ai import guidance as g
from app.corporate import acn_fcff

TEXT = g.source_text()
DRIVERS = acn_fcff.load_drivers()

CORRECT = {
    "fiscal_year": "FY2027",
    "revenue_growth_local_currency": {"low_pct": 3, "high_pct": 6, "quote": "Revenue Growth (Local Currency) 3% - 6%"},
    "fx_impact": {"pct": 0, "quote": "Foreign-Exchange Impact on Results flat"},
    "operating_margin": {"low_pct": 15.9, "high_pct": 16.1, "basis": "GAAP", "quote": "Operating Margin 15.9% - 16.1%"},
    "effective_tax_rate": {"low_pct": 24.5, "high_pct": 26.5, "quote": "Annual Effective Tax Rate 24.5% - 26.5%"},
    "capex": {"usd_millions": 900, "quote": "Property & Equipment Additions $900M"},
}


def reply(obj, fenced=False):
    body = json.dumps(obj)
    return f"```json\n{body}\n```" if fenced else body


def wrong(**changes):
    obj = copy.deepcopy(CORRECT)
    for path, value in changes.items():
        field, key = path.split("__")
        obj[field][key] = value
    return obj


# ---- guard ---------------------------------------------------------------------------------
def test_guard_accepts_the_correct_extraction():
    res = g.guard(CORRECT, TEXT)
    assert res["ok"], res["errors"]


def test_guard_rejects_the_first_quarter_range():
    obj = wrong(revenue_growth_local_currency__low_pct=2,
                revenue_growth_local_currency__quote="Revenue Growth (Local Currency) 2% - 6%")
    res = g.guard(obj, TEXT)
    assert not res["ok"] and any("quarterly heading" in e for e in res["errors"])


def test_guard_rejects_an_invented_quote():
    res = g.guard(wrong(effective_tax_rate__quote="Annual Effective Tax Rate 23% - 25%",
                        effective_tax_rate__low_pct=23, effective_tax_rate__high_pct=25), TEXT)
    assert not res["ok"] and any("not found verbatim" in e for e in res["errors"])


def test_guard_rejects_a_number_that_is_not_in_its_quote():
    res = g.guard(wrong(operating_margin__high_pct=16.5), TEXT)
    assert not res["ok"] and any("does not appear in its quote" in e for e in res["errors"])


def test_guard_rejects_adjusted_margin_basis():
    res = g.guard(wrong(operating_margin__basis="adjusted"), TEXT)
    assert not res["ok"] and any("GAAP" in e for e in res["errors"])


@pytest.mark.parametrize("bad", [None, "3", True, 300])
def test_guard_rejects_bad_numbers(bad):
    assert not g.guard(wrong(revenue_growth_local_currency__high_pct=bad), TEXT)["ok"]


def test_guard_rejects_low_above_high_and_missing_fields():
    obj = wrong(revenue_growth_local_currency__low_pct=6, revenue_growth_local_currency__high_pct=3)
    assert not g.guard(obj, TEXT)["ok"]
    obj = copy.deepcopy(CORRECT)
    obj["capex"] = None
    assert not g.guard(obj, TEXT)["ok"]


def test_parse_reply_accepts_fenced_json_and_rejects_prose():
    assert g.parse_reply(reply(CORRECT, fenced=True)) == CORRECT
    assert g.parse_reply("Sure! " + reply(CORRECT) + " Hope that helps.") == CORRECT
    with pytest.raises(ValueError):
        g.parse_reply("I could not find the guidance.")


# ---- why this needs AI: a label match takes the wrong number ---------------------------------
def test_naive_label_match_picks_the_first_quarter_range():
    """The baseline plain code would use: first match of the growth label. It returns 2%-6% (Q1),
    not the full-year 3%-6%. Reading which table a row belongs to is the AI's job (and the guard's check)."""
    m = re.search(r"revenue growth \(local currency\)\s*(\d+)%\s*-\s*(\d+)%", g.normalize(TEXT))
    assert (m.group(1), m.group(2)) == ("2", "6")


# ---- guidance -> drivers: the known answer ---------------------------------------------------
def test_correct_guidance_reproduces_edition_b_drivers_exactly():
    values = g.guard(CORRECT, TEXT)["values"]
    new, derivation = g.drivers_from_guidance(values, DRIVERS)
    assert derivation["fy2027_growth"] == pytest.approx({"low": 0.005, "base": 0.0225, "high": 0.04})
    assert all(r["match"] for r in g.compare_with_human(derivation, DRIVERS))
    assert round(acn_fcff.valuation_range(new)["base"], 2) == 214.73


def test_ai_output_is_load_bearing_different_guidance_changes_the_decision_input():
    obj = copy.deepcopy(CORRECT)
    values = g.guard(obj, TEXT)["values"]
    values["revenue_growth_local_currency"] = {"low_pct": 1.0, "high_pct": 4.0}   # what a lower guide would do
    new, _ = g.drivers_from_guidance(values, DRIVERS)
    assert acn_fcff.valuation_range(new)["base"] < acn_fcff.valuation_range(DRIVERS)["base"]


# ---- field-level fallback (chosen 2026-12-03) --------------------------------------------------
def test_human_guidance_alone_reproduces_the_edition_b_drivers():
    """With no AI field at all, the mapping rebuilds the human-verified case drivers exactly."""
    new, der = g.drivers_from_guidance({}, DRIVERS)
    assert all(r["match"] for r in g.compare_with_human(der, DRIVERS))
    assert set(der["sources"].values()) == {"human-verified"}


def test_reply_missing_the_margin_uses_ai_for_the_rest_and_human_for_the_margin():
    """Same shape as the first real gemma reply (2026-12-03): operating margin all null."""
    obj = copy.deepcopy(CORRECT)
    obj["operating_margin"] = {"low_pct": None, "high_pct": None, "basis": None, "quote": None}
    res = g.guard(obj, TEXT)
    assert not res["ok"] and res["usable"]
    assert res["fields_ok"] == {"revenue_growth_local_currency": True, "fx_impact": True,
                                "operating_margin": False, "effective_tax_rate": True, "capex": True}
    new, der = g.drivers_from_guidance(res["values"], DRIVERS)
    assert der["driver_sources"] == {"growth": "AI", "operating_margin": "human-verified", "tax_rate": "AI"}
    assert round(acn_fcff.valuation_range(new)["base"], 2) == 214.73


def test_a_failed_field_is_never_used_even_partly():
    obj = wrong(effective_tax_rate__high_pct=27.0)   # high not in its quote -> whole field rejected
    res = g.guard(obj, TEXT)
    assert res["usable"] and "effective_tax_rate" not in res["values"]
    _, der = g.drivers_from_guidance(res["values"], DRIVERS)
    assert der["tax_rate"] == pytest.approx(0.255) and der["driver_sources"]["tax_rate"] == "human-verified"


def test_only_a_display_field_passing_is_not_usable():
    obj = {"fiscal_year": "FY2027", "capex": CORRECT["capex"]}
    res = g.guard(obj, TEXT)
    assert res["fields_ok"]["capex"] and not res["usable"]


def test_mixed_run_is_labelled_mixed_in_resolve(tmp_path, monkeypatch):
    monkeypatch.setattr(g, "AI_DIR", tmp_path)
    monkeypatch.setattr(g, "CACHE_FILE", tmp_path / "guidance_cached.json")
    obj = copy.deepcopy(CORRECT)
    obj["operating_margin"] = None
    out = g.resolve_drivers("manual", DRIVERS, manual_reply=reply(obj))
    assert out["source"].startswith("MIXED") and "operating_margin" in out["source"]
    assert out["fallback_reason"].startswith("Field-level fallback")
    assert (tmp_path / "guidance_cached.json").exists()          # usable -> cached mode can reproduce it


# ---- prompt versions (v2 adopted 2026-12-08) ----------------------------------------------------
def test_v2_is_the_default_and_v1_is_kept_unchanged():
    assert g.PROMPT_VERSION == "guidance-v2"
    v1 = g.build_messages(TEXT, "guidance-v1")
    assert g.sha256(json.dumps(v1, sort_keys=True)).startswith("4d38b7aef607")   # hash in the Dec 3 and Dec 8 v1 records
    v2 = g.build_messages(TEXT)[1]["content"]
    assert "FULL-YEAR GAAP operating margin" in v2 and "null_reason" in v2


def test_saved_live_v2_reply_passes_every_field_when_re_guarded():
    rec = json.loads((g.AI_DIR / "guidance_live_promptv2_b0c026caafb3_guardv2.json").read_text(encoding="utf-8"))
    assert rec["prompt_version"] == "guidance-v2"
    res = g.guard(rec["parsed"], TEXT)
    assert res["ok"] and res["values"]["operating_margin"] == {"low_pct": 15.9, "high_pct": 16.1}


def test_unknown_prompt_version_is_refused():
    with pytest.raises(ValueError, match="Unknown prompt version"):
        g.build_messages(TEXT, "guidance-v9")


# ---- toggle and fallback ---------------------------------------------------------------------
def test_mode_off_uses_human_drivers():
    out = g.resolve_drivers("off", DRIVERS)
    assert out["drivers"] is DRIVERS and out["record"] is None


def test_live_without_key_falls_back_to_human_drivers(monkeypatch):
    monkeypatch.delenv(gc.KEY_ENV, raising=False)
    out = g.resolve_drivers("live", DRIVERS)
    assert out["drivers"] is DRIVERS and "GENAI_API_KEY is not set" in out["fallback_reason"]


def test_manual_mode_saves_the_exact_prompt_then_guards_the_pasted_reply(tmp_path, monkeypatch):
    monkeypatch.setattr(g, "AI_DIR", tmp_path)
    monkeypatch.setattr(g, "MANUAL_PROMPT_FILE", tmp_path / "manual_prompt.txt")
    monkeypatch.setattr(g, "CACHE_FILE", tmp_path / "guidance_cached.json")
    monkeypatch.setattr(g, "ROOT", tmp_path)
    first = g.resolve_drivers("manual", DRIVERS)
    assert first["drivers"] is DRIVERS
    saved = (tmp_path / "manual_prompt.txt").read_text(encoding="utf-8")
    assert g.SYSTEM_PROMPT in saved and "Full Year Fiscal 2027 Outlook" in saved
    good = g.resolve_drivers("manual", DRIVERS, manual_reply=reply(CORRECT, fenced=True))
    assert good["fallback_reason"] is None and good["derivation"] is not None
    bad_obj = copy.deepcopy(CORRECT)
    bad_obj["fiscal_year"] = "FY2026"                       # a global error rejects the whole reply
    bad = g.resolve_drivers("manual", DRIVERS, manual_reply=reply(bad_obj))
    assert bad["drivers"] is DRIVERS and "failed the guard" in bad["fallback_reason"]
    # both replies kept as evidence, once each; only the passing one became the cache
    g.resolve_drivers("manual", DRIVERS, manual_reply=reply(CORRECT, fenced=True))   # an app rerun
    assert len(list(tmp_path.glob("guidance_manual_*.json"))) == 2
    assert json.loads((tmp_path / "guidance_cached.json").read_text(encoding="utf-8"))["guard"]["ok"]


def test_live_mode_with_a_mocked_api_saves_a_record_and_the_cache_is_re_guarded(tmp_path, monkeypatch):
    monkeypatch.setattr(g, "AI_DIR", tmp_path)
    monkeypatch.setattr(g, "CACHE_FILE", tmp_path / "guidance_cached.json")
    record = g.extract_guidance(check_model=False, chat=lambda msgs: {"content": reply(CORRECT), "model": gc.MODEL,
                                                                      "attempts": 1})
    assert record["guard"]["ok"] and (tmp_path / "guidance_cached.json").exists()
    cached = g.load_cache()
    assert cached["origin"] == "cached" and cached["guard"]["ok"]
    # tamper with the cache: the re-guard catches it
    data = json.loads((tmp_path / "guidance_cached.json").read_text(encoding="utf-8"))
    data["parsed"]["capex"]["usd_millions"] = 9000
    (tmp_path / "guidance_cached.json").write_text(json.dumps(data), encoding="utf-8")
    assert not g.load_cache()["guard"]["ok"]


def test_integration_runs_on_ai_drivers():
    values = g.guard(CORRECT, TEXT)["values"]
    new, _ = g.drivers_from_guidance(values, DRIVERS)
    rows = integration.run(new)["decision"]["rows"]
    assert [round(r["value_per_share"], 2) for r in rows] == [197.17, 214.73, 227.49]


# ---- client: key safety, null responses, backoff, rate limit ----------------------------------
def test_missing_key_message_is_clear(monkeypatch):
    monkeypatch.delenv(gc.KEY_ENV, raising=False)
    with pytest.raises(gc.MissingKeyError, match="GENAI_API_KEY is not set"):
        gc.get_key()


def test_chat_retries_json_null_and_empty_choices_with_backoff_then_succeeds():
    replies = iter([None, {"choices": []}, {"choices": [{"message": {"content": ""}}]},
                    {"choices": [{"message": {"content": "ok"}}], "model": gc.MODEL}])
    sleeps = []
    out = gc.chat([{"role": "user", "content": "x"}], key="test-key", request=lambda *a, **k: next(replies),
                  sleep=sleeps.append, limiter=gc.RateLimiter(sleep=lambda s: None))
    assert out["content"] == "ok" and out["attempts"] == 4
    assert len(sleeps) == 3 and sleeps[0] < sleeps[1] < sleeps[2] and sleeps[0] >= 2.0


def test_chat_gives_up_after_max_attempts_and_never_leaks_the_key():
    secret = "sk-THIS-MUST-NOT-APPEAR"  # scan-secrets: fake value
    def boom(*a, **k):
        raise OSError(f"connection reset while sending {secret}")
    with pytest.raises(gc.GenAIError) as exc:
        gc.chat([{"role": "user", "content": "x"}], key=secret, request=boom, sleep=lambda s: None,
                max_attempts=3, limiter=gc.RateLimiter(sleep=lambda s: None))
    assert secret not in str(exc.value) and "after 3 attempts" in str(exc.value)


def test_rate_limiter_never_allows_more_than_the_limit_per_minute():
    now = [0.0]
    def sleep(s):
        now[0] += s
    lim = gc.RateLimiter(limit=gc.RATE_LIMIT, clock=lambda: now[0], sleep=sleep)
    stamps = []
    for _ in range(50):
        lim.wait()
        stamps.append(now[0])
    for i, t in enumerate(stamps):
        assert sum(1 for u in stamps if t <= u < t + 60) <= gc.RATE_LIMIT
    assert gc.RATE_LIMIT < 20
