"""THE LOAD-BEARING AI COMPONENT: extract Accenture's FY2027 guidance from its earnings release.

    extract_guidance()      file app/ai/guidance.py   <- named in the manifest
    guard()                 checks the AI output before anything uses it
    drivers_from_guidance() turns accepted guidance into the DCF case drivers

What the AI does that plain code cannot: read a 34,000-character release whose outlook appears
three times in different forms (a prose highlight, a first-quarter table and a full-year
table), and pick the FULL-YEAR, GAAP, local-currency figures. The first-quarter growth range
(2%-6%) sits a few lines above the full-year range (3%-6%) under an identical label, so a
pattern match on the label takes the wrong one (tests/test_ai_guidance.py shows this).

How the output moves the decision: FY2027 organic growth for the low / base / high cases is
local-currency growth less the inorganic contribution, plus FX:
    low = LC low - inorganic high + FX;  high = LC high - inorganic low + FX;  base = midpoint
and the base FY2027 operating margin and the tax rate are the guided midpoints. Those drivers
set the value range that is handed to the mandate.

The inorganic contribution (2%-2.5%) is NOT in the release (it was said on the earnings
call), so it stays a human-verified input in data/acn_editionb_drivers.json.

Modes (AI on/off toggle):
  off     : human-verified drivers file only; no AI.
  cached  : the last guarded live response saved in results/ai/ (lets a stranger reproduce
            the AI-on result without a key).
  live    : call Purdue GenAI Studio now; on an API failure, fall back to 'off' and say why.

Field-level fallback (chosen by Brandon, 2026-12-03): the guard checks each field on its own.
A field with any error is not used; its human-verified value is used instead, and the app
labels the run MIXED and names the field. A global error (not JSON, wrong fiscal year), or no
model field passing, rejects the whole reply.
  manual  : the documented manual protocol: the exact prompt is saved to
            results/ai/manual_prompt.txt; paste the model's reply and it goes through the
            same guard.

AI use: written with Claude (Anthropic, Claude Code). The schema, the mapping and every
decision are Brandon Oganovich's. Education, not investment advice.
"""
from __future__ import annotations

import copy
import hashlib
import html
import json
import re
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

from app.ai import genai_client

ROOT = Path(__file__).resolve().parents[2]
SOURCE_FILE = ROOT / "data" / "raw" / "sec_acn_8k_2026-10-01" / "q4fy26earnings8-kexhibit.htm"
SOURCE_META = {"document": "Accenture Q4 and full-year FY2026 earnings release (8-K Ex. 99.1)",
               "filed": "2026-10-01", "accession": "0001467373-26-000037",
               "url": "https://www.sec.gov/Archives/edgar/data/1467373/000146737326000037/q4fy26earnings8-kexhibit.htm"}
AI_DIR = ROOT / "results" / "ai"
CACHE_FILE = AI_DIR / "guidance_cached.json"
MANUAL_PROMPT_FILE = AI_DIR / "manual_prompt.txt"
MODES = ("off", "cached", "live", "manual")
PROMPT_VERSION = "guidance-v2"     # adopted by Brandon 2026-12-08 after the v1/v2 comparison; v1 kept in PROMPTS

# field -> (keys, plausible bounds in the field's unit)
FIELDS = {
    "revenue_growth_local_currency": (("low_pct", "high_pct"), (-20.0, 30.0)),
    "fx_impact": (("pct",), (-15.0, 15.0)),
    "operating_margin": (("low_pct", "high_pct"), (0.0, 50.0)),
    "effective_tax_rate": (("low_pct", "high_pct"), (0.0, 50.0)),
    "capex": (("usd_millions",), (0.0, 100_000.0)),
}


# ------------------------------------------------------------------ source text
class _Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip += 1
        elif tag in ("p", "div", "tr", "br", "li", "td", "th", "h1", "h2", "h3"):
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def normalize(text: str) -> str:
    """For quote matching: unescape, unify dashes/quotes/spaces, collapse whitespace, casefold."""
    t = html.unescape(text)
    t = re.sub(r"[‐-―−]", "-", t)
    t = re.sub(r"[‘’]", "'", t)
    t = re.sub(r"[“”]", '"', t)
    t = t.replace(" ", " ")
    return re.sub(r"\s+", " ", t).strip().casefold()


def source_text(path: Path = SOURCE_FILE) -> str:
    p = _Text()
    p.feed(Path(path).read_text(encoding="utf-8"))
    return re.sub(r"\s+", " ", html.unescape("".join(p.parts))).strip()


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ------------------------------------------------------------------ prompt
SYSTEM_PROMPT = (
    "You extract forward guidance from a company's earnings release. You answer with one JSON "
    "object and nothing else. You copy quotes character for character from the release. If a "
    "value is not in the release, you write null; you never estimate.")

USER_TEMPLATE = """From the earnings release below, extract the company's guidance for the NEXT FULL FISCAL YEAR \
(not the next quarter, and not results already reported).

Return exactly this JSON (numbers as plain numbers, percent values in percent, e.g. 3.5 for 3.5%):
{{
  "fiscal_year": "the fiscal year the guidance is for, e.g. FY2027",
  "revenue_growth_local_currency": {{"low_pct": number, "high_pct": number, "quote": "verbatim text"}},
  "fx_impact": {{"pct": number, "quote": "verbatim text"}},
  "operating_margin": {{"low_pct": number, "high_pct": number, "basis": "GAAP or adjusted", "quote": "verbatim text"}},
  "effective_tax_rate": {{"low_pct": number, "high_pct": number, "quote": "verbatim text"}},
  "capex": {{"usd_millions": number, "quote": "verbatim text"}}
}}

Rules:
- Full-year guidance only. The release may also give first-quarter guidance under the same labels; ignore it.
- "quote" is the shortest exact passage from the release that contains the label and the number(s).
- If foreign-exchange impact is described as "flat", pct is 0.
- capex means property and equipment additions, in USD millions.
- If something is not in the release, use null for that whole field.

RELEASE:
<<<
{text}
>>>"""


#  Prompt v2 (specified by Brandon, 2026-12-08): ask explicitly for the full-year GAAP operating-margin
#  range and its quote, distinguish it from quarterly or adjusted figures, and require a reason for any null.
#  Same JSON shape and the same guard as v1. Adopted as the default on 2026-12-08: in the live comparison it
#  extracted the margin (15.9%-16.1%, GAAP) that v1 returned as null twice.
USER_TEMPLATE_V2 = USER_TEMPLATE.replace(
    "- If something is not in the release, use null for that whole field.",
    "- operating_margin is the FULL-YEAR GAAP operating margin range for the next fiscal year, with the quote that "
    "states it. Do not use a quarterly margin, a margin already reported for a past period, or an adjusted (non-GAAP) "
    "margin. A margin range that the release states together with its expansion over the prior year's GAAP margin is "
    "a GAAP range, even if an expansion over the adjusted margin is also shown; set basis to \"GAAP\".\n"
    "- If you cannot fill a field, do not write null. Instead write {{\"null_reason\": \"...\"}} for that field, "
    "explaining what you looked for and why it is missing.")
PROMPTS = {"guidance-v1": USER_TEMPLATE, "guidance-v2": USER_TEMPLATE_V2}


def build_messages(text: str, prompt_version: str = PROMPT_VERSION) -> list[dict]:
    if prompt_version not in PROMPTS:
        raise ValueError(f"Unknown prompt version {prompt_version!r}; choose from {sorted(PROMPTS)}.")
    return [{"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": PROMPTS[prompt_version].format(text=text)}]


def write_manual_prompt(text: str | None = None) -> Path:
    """Manual protocol, step 1: save the exact prompt to paste into GenAI Studio's chat."""
    text = text or source_text()
    msgs = build_messages(text)
    AI_DIR.mkdir(parents=True, exist_ok=True)
    MANUAL_PROMPT_FILE.write_text(
        f"MANUAL PROTOCOL ({PROMPT_VERSION}). Model: {genai_client.MODEL} in Purdue GenAI Studio.\n"
        f"Source: {SOURCE_META['url']} (sha256 of extracted text {sha256(text)})\n"
        "Paste everything between the lines into a new chat (system prompt first if the UI allows it,\n"
        "otherwise paste both parts as one message). Paste the model's whole reply into the app.\n"
        + "=" * 72 + "\n[SYSTEM]\n" + msgs[0]["content"] + "\n\n[USER]\n" + msgs[1]["content"] + "\n" + "=" * 72 + "\n",
        encoding="utf-8")
    return MANUAL_PROMPT_FILE


# ------------------------------------------------------------------ parse and guard
def parse_reply(content: str) -> dict:
    """Model reply -> dict. Accepts a fenced ```json block; rejects anything that is not one object."""
    t = content.strip()
    fence = re.search(r"```(?:json)?\s*(\{.*\})\s*```", t, re.S)
    if fence:
        t = fence.group(1)
    elif not t.startswith("{"):
        start, end = t.find("{"), t.rfind("}")
        if start < 0 or end < start:
            raise ValueError("Reply contains no JSON object.")
        t = t[start:end + 1]
    obj = json.loads(t)
    if not isinstance(obj, dict):
        raise ValueError("Reply JSON is not an object.")
    return obj


_PERIOD = re.compile(r"\b(first|second|third|fourth)[- ]quarter\b|\bq[1-4]\b|\bfor the quarter\b|\bfull[- ]year\b",
                     re.I)


def _period_before(norm_source: str, start: int, end: int) -> str | None:
    """The last period marker at or before the end of the quote: 'full-year' or a quarter."""
    last = None
    for m in _PERIOD.finditer(norm_source, 0, end):
        last = m.group(0)
    if last is None:
        return None
    return "full-year" if last.replace(" ", "-").startswith("full") else "quarter"


def _number_forms(x: float) -> list[str]:
    forms = {f"{x:g}", f"{x:.1f}", f"{x:.2f}".rstrip("0").rstrip("."), str(int(x)) if float(x).is_integer() else f"{x:g}"}
    return [f for f in forms if f]


GUARD_VERSION = "guard-v2 (field-level, 2026-12-03)"
WIRED = ("revenue_growth_local_currency", "fx_impact", "operating_margin", "effective_tax_rate")


def guard(obj: dict, text: str) -> dict:
    """Check the AI output before use, field by field.

    Returns {"ok", "usable", "errors", "global_errors", "field_errors", "fields_ok", "warnings",
    "values", "version"}:
      ok       every field passed
      usable   no global error and at least one field that feeds the model passed; the failed
               fields fall back to human-verified values (field-level fallback, chosen 2026-12-03)
    Global check (fails the whole reply): it is a JSON object for fiscal year 2027.
    Field checks: schema and types; plausible bounds; low <= high; GAAP margin basis; the quote
    appears verbatim in the release; every number appears inside its own quote; the quote sits
    under a full-year marker, not a quarter marker. A field with ANY error is not used."""
    warnings, values = [], {}
    global_errors, field_errors = [], {f: [] for f in FIELDS}
    norm_src = normalize(text)
    if not isinstance(obj, dict):
        return {"ok": False, "usable": False, "errors": ["Output is not a JSON object."],
                "global_errors": ["Output is not a JSON object."], "field_errors": {}, "fields_ok": {},
                "warnings": [], "values": {}, "version": GUARD_VERSION}
    fy = str(obj.get("fiscal_year", ""))
    if "2027" not in fy:
        global_errors.append(f"fiscal_year is '{fy}', expected FY2027.")
    for field, (keys, (lo_b, hi_b)) in FIELDS.items():
        errors = field_errors[field]
        item = obj.get(field)
        if not isinstance(item, dict):
            errors.append(f"{field}: missing or null.")
            continue
        nums = {}
        for k in keys:
            v = item.get(k)
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                errors.append(f"{field}.{k}: not a number ({v!r}).")
            elif not lo_b <= v <= hi_b:
                errors.append(f"{field}.{k} = {v} is outside the plausible range {lo_b} to {hi_b}.")
            else:
                nums[k] = float(v)
        if len(nums) == 2 and nums[keys[0]] > nums[keys[1]]:
            errors.append(f"{field}: low {nums[keys[0]]} is above high {nums[keys[1]]}.")
        quote = item.get("quote")
        if not isinstance(quote, str) or not quote.strip():
            errors.append(f"{field}: no quote.")
        else:
            nq = normalize(quote)
            pos = norm_src.find(nq)
            if pos < 0:
                errors.append(f"{field}: quote not found verbatim in the release: {quote!r}")
            else:
                period = _period_before(norm_src, pos, pos + len(nq))
                if period == "quarter":
                    errors.append(f"{field}: quote sits under a quarterly heading, not full-year: {quote!r}")
                elif period is None:
                    warnings.append(f"{field}: no period marker found before the quote.")
            for k, v in nums.items():
                if field == "fx_impact" and v == 0 and "flat" in nq:
                    continue
                if field == "capex" and (f"{v / 1000:g}b" in nq.replace(" ", "") or f"{v / 1000:g} billion" in nq):
                    continue
                if not any(f in nq for f in _number_forms(v)):
                    errors.append(f"{field}.{k} = {v:g} does not appear in its quote: {quote!r}")
        if field == "operating_margin" and str(item.get("basis", "")).strip().upper() != "GAAP":
            errors.append(f"operating_margin.basis is {item.get('basis')!r}; the model needs GAAP.")
        if not errors:
            values[field] = nums
    fields_ok = {f: not e for f, e in field_errors.items()}
    all_errors = global_errors + [e for f in FIELDS for e in field_errors[f]]
    return {"ok": not all_errors, "usable": not global_errors and any(fields_ok[f] for f in WIRED),
            "errors": all_errors, "global_errors": global_errors, "field_errors": field_errors,
            "fields_ok": fields_ok, "warnings": warnings, "values": values, "version": GUARD_VERSION}


# ------------------------------------------------------------------ guidance -> drivers
def human_guidance(drivers: dict) -> dict:
    """The human-verified guidance, in the same shape as guard()["values"]."""
    h = drivers["guidance_human"]
    return {
        "revenue_growth_local_currency": {k: h["fy2027_local_currency_growth"][k] for k in ("low_pct", "high_pct")},
        "fx_impact": {"pct": h["fy2027_fx_impact_pct"]["value"]},
        "operating_margin": {k: h["fy2027_operating_margin"][k] for k in ("low_pct", "high_pct")},
        "effective_tax_rate": {k: h["fy2027_tax_rate"][k] for k in ("low_pct", "high_pct")},
        "capex": {"usd_millions": h["fy2027_capex_usd_m"]["value"]},
    }


def drivers_from_guidance(values: dict, drivers: dict) -> tuple[dict, dict]:
    """Guidance -> new drivers (FY2027 growth in each case, base FY2027 margin, tax rate).

    Field-level fallback: each guidance field the AI got through the guard is used; every field
    missing from `values` (failed or absent) takes the human-verified value instead, and
    derivation["sources"] says which. Returns (new_drivers, derivation)."""
    human = human_guidance(drivers)
    used = {f: values.get(f) or human[f] for f in FIELDS}
    sources = {f: "AI" if values.get(f) else "human-verified" for f in FIELDS}
    inorg = drivers["guidance_human"]["fy2027_inorganic_contribution"]
    lc, fx = used["revenue_growth_local_currency"], used["fx_impact"]["pct"]
    organic_low = (lc["low_pct"] - inorg["high_pct"] + fx) / 100
    organic_high = (lc["high_pct"] - inorg["low_pct"] + fx) / 100
    organic_mid = (organic_low + organic_high) / 2
    margin = (used["operating_margin"]["low_pct"] + used["operating_margin"]["high_pct"]) / 200
    tax = (used["effective_tax_rate"]["low_pct"] + used["effective_tax_rate"]["high_pct"]) / 200
    new = copy.deepcopy(drivers)
    for case, g in (("low", organic_low), ("base", organic_mid), ("high", organic_high)):
        new["cases"][case]["growth"][0] = g
    new["operating"]["fy2027_operating_margin_base"]["value"] = margin
    new["operating"]["tax_rate"]["value"] = tax
    growth_src = ("AI" if "AI" == sources["revenue_growth_local_currency"] == sources["fx_impact"]
                  else "human-verified" if sources["revenue_growth_local_currency"] == sources["fx_impact"]
                  else f"LC growth {sources['revenue_growth_local_currency']}, FX {sources['fx_impact']}")
    derivation = {
        "fy2027_growth": {"low": organic_low, "base": organic_mid, "high": organic_high},
        "formula": "organic = local-currency growth - inorganic contribution + FX",
        "inorganic_pct": (inorg["low_pct"], inorg["high_pct"]), "fx_pct": fx,
        "operating_margin_base": margin, "tax_rate": tax,
        "capex_guide_usd_m": used["capex"]["usd_millions"],
        "sources": sources,
        "driver_sources": {"growth": growth_src, "operating_margin": sources["operating_margin"],
                           "tax_rate": sources["effective_tax_rate"]},
        "not_wired": "Capex guidance is shown for comparison only; the model keeps the Edition B capex convention.",
    }
    return new, derivation


def compare_with_human(derivation: dict, drivers: dict) -> list[dict]:
    """Each driver: the human-verified value, the value used in this run, and where it came from."""
    ds = derivation["driver_sources"]
    rows = [{"driver": f"FY2027 growth, {case}", "human": drivers["cases"][case]["growth"][0],
             "used": derivation["fy2027_growth"][case], "source": ds["growth"]} for case in ("low", "base", "high")]
    rows.append({"driver": "FY2027 operating margin, base",
                 "human": drivers["operating"]["fy2027_operating_margin_base"]["value"],
                 "used": derivation["operating_margin_base"], "source": ds["operating_margin"]})
    rows.append({"driver": "Tax rate", "human": drivers["operating"]["tax_rate"]["value"],
                 "used": derivation["tax_rate"], "source": ds["tax_rate"]})
    for r in rows:
        r["match"] = abs(r["human"] - r["used"]) < 1e-9
    return rows


# ------------------------------------------------------------------ the call
def extract_guidance(text: str | None = None, check_model: bool = True, chat=None,
                     prompt_version: str = PROMPT_VERSION, update_cache: bool = True) -> dict:
    """THE AI CALL. Sends the release to gemma4:26b-a4b, parses and guards the reply, and saves
    the full record (prompt hash, source hash, raw reply, guard result) to results/ai/.
    Raises genai_client.GenAIError on API failure; a guard failure is returned, not raised.
    update_cache=False keeps the reply out of 'cached' mode (used to compare prompt versions)."""
    text = text or source_text()
    messages = build_messages(text, prompt_version)
    if check_model:
        genai_client.check_model_access()
    reply = (chat or genai_client.chat)(messages)
    record = _record(reply["content"], text, messages, origin="live", model=reply.get("model"),
                     attempts=reply.get("attempts"), prompt_version=prompt_version)
    record["saved_to"] = _shown(save_record(record, update_cache=update_cache))
    return record


def _shown(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def from_manual_reply(content: str, text: str | None = None) -> dict:
    """Manual protocol, step 2: a reply pasted from GenAI Studio's chat goes through the same guard,
    and is saved as evidence exactly like a live reply."""
    text = text or source_text()
    record = _record(content, text, build_messages(text), origin="manual",
                     model=genai_client.MODEL + " (GenAI Studio web chat, manual protocol)")
    record["saved_to"] = _shown(save_record(record))
    return record


def _record(content: str, text: str, messages: list[dict], origin: str, model=None, attempts=None,
            prompt_version: str = PROMPT_VERSION) -> dict:
    try:
        parsed = parse_reply(content)
        g = guard(parsed, text)
    except (ValueError, json.JSONDecodeError) as exc:
        msg = f"Could not parse the reply as JSON: {exc}"
        parsed, g = None, {"ok": False, "usable": False, "errors": [msg], "global_errors": [msg],
                           "field_errors": {}, "fields_ok": {}, "warnings": [], "values": {},
                           "version": GUARD_VERSION}
    return {"origin": origin, "model": model, "attempts": attempts, "prompt_version": prompt_version,
            "interaction_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "source": SOURCE_META, "source_text_sha256": sha256(text),
            "prompt_sha256": sha256(json.dumps(messages, sort_keys=True)),
            "reply": content, "parsed": parsed, "guard": g}


def save_record(record: dict, update_cache: bool = True) -> Path:
    """Every reply, passed or failed, is kept as evidence: results/ai/guidance_<origin>_<reply hash>.json
    (prompt versions after v1 add their version to the name). The same reply under the same guard
    version is saved once (app reruns do not duplicate it). A usable reply (at least one model field
    passed) also becomes the cache used by mode 'cached', unless update_cache is False."""
    AI_DIR.mkdir(parents=True, exist_ok=True)
    gv = re.sub(r"\W+", "", record["guard"].get("version", "guard-v1").split(" ")[0])
    pv = record.get("prompt_version", "guidance-v1")
    tag = "" if pv == "guidance-v1" else "_" + re.sub(r"\W+", "", pv.replace("guidance-", "prompt"))
    path = AI_DIR / f"guidance_{record['origin']}{tag}_{sha256(record['reply'])[:12]}_{gv}.json"
    if not path.exists():
        path.write_text(json.dumps(record, indent=2), encoding="utf-8")
    if update_cache and record["guard"].get("usable"):
        CACHE_FILE.write_text(path.read_text(encoding="utf-8"), encoding="utf-8")
    return path


def reguard_saved(path: Path) -> dict:
    """Re-check a saved reply under the CURRENT guard. Not a new AI interaction: the reply and its
    original interaction time are kept; the old record file is left unchanged."""
    old = json.loads(Path(path).read_text(encoding="utf-8"))
    text = source_text()
    if old.get("source_text_sha256") != sha256(text):
        raise ValueError("The saved reply was made from a different source text.")
    record = dict(old)
    record["guard"] = guard(old["parsed"], text) if old.get("parsed") is not None else old["guard"]
    record["reguarded_from"] = Path(path).name
    record["reguarded_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    record["saved_to"] = _shown(save_record(record))
    return record


def load_cache() -> dict:
    if not CACHE_FILE.exists():
        raise FileNotFoundError("No cached AI extraction yet (results/ai/guidance_cached.json). Run mode 'live' once.")
    record = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
    text = source_text()
    if record.get("source_text_sha256") != sha256(text):
        raise ValueError("The cached extraction was made from a different source text; re-run 'live'.")
    record["guard"] = guard(record["parsed"], text)          # re-check, never trust the file
    record["origin"] = "cached"
    return record


# ------------------------------------------------------------------ one entry point for the app
def resolve_drivers(mode: str, human_drivers: dict, manual_reply: str | None = None) -> dict:
    """AI on/off toggle. Always returns drivers; says where they came from and why."""
    if mode not in MODES:
        raise ValueError(f"AI mode must be one of {MODES}.")
    out = {"mode": mode, "drivers": human_drivers, "source": "human-verified drivers (AI off)",
           "record": None, "derivation": None, "comparison": None, "fallback_reason": None}
    if mode == "off":
        return out
    try:
        if mode == "live":
            record = extract_guidance()
        elif mode == "cached":
            record = load_cache()
        else:
            if not manual_reply or not manual_reply.strip():
                write_manual_prompt()
                out["fallback_reason"] = f"Manual mode: paste the reply to the prompt saved in {MANUAL_PROMPT_FILE.relative_to(ROOT)}."
                return out
            record = from_manual_reply(manual_reply)
    except (genai_client.GenAIError, FileNotFoundError, ValueError) as exc:
        out["fallback_reason"] = f"{type(exc).__name__}: {exc}"
        return out
    out["record"] = record
    g = record["guard"]
    if not g.get("usable"):
        out["fallback_reason"] = "AI output failed the guard: " + "; ".join(g["errors"])
        return out
    new, derivation = drivers_from_guidance(g["values"], human_drivers)
    failed = [f for f, ok in g["fields_ok"].items() if not ok]
    if g["ok"]:
        source = f"AI-extracted guidance ({record['origin']}, {record['model']}), every field passed the guard"
    else:
        source = (f"MIXED: AI-extracted guidance ({record['origin']}, {record['model']}) for the fields that passed "
                  f"the guard; human-verified values for {', '.join(failed)} (field-level fallback)")
        out["fallback_reason"] = ("Field-level fallback: human-verified values used for " + ", ".join(failed)
                                  + ". Guard: " + " ".join(g["errors"]))
    out.update(drivers=new, derivation=derivation, comparison=compare_with_human(derivation, human_drivers),
               source=source)
    return out
