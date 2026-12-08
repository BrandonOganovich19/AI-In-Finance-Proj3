# Validation and AI use

**AI use:** [Brandon: which AI you used and for what. Draft, edit freely: "I used Claude (Anthropic, Claude Code desktop app) to build and test the code and draft documents. Inside the system, Purdue GenAI Studio's gemma4:26b-a4b extracts Accenture's FY2027 guidance from its earnings release; a guard checks it before it can change the valuation."]

**Ownership and purpose:** [Brandon: the analysis and the decision are mine; education, not investment advice.]

> SCAFFOLD. Sections 1–4 and 6 are filled in during the tests and docs steps. Section 5 (the Locked Changed-Input Record) gets its own template. Nothing in square brackets is written for you; replace it yourself.

## 1. Sources and as-of boundary

See `data/SOURCES.md` (data card and lineage). [Summarise here in the docs step.]

## 2. Tests and results

[Full test table filled in during the docs step. Run `.\.venv\Scripts\python.exe -m pytest -q`: 74 passed on 2026-12-08.]

### Cross-component test (base requirement 5): `tests/test_cross_component.py`, `app/checks.py`

**(1) Contradiction between the components: the equity premium.**

| | Corporate (Edition B DCF) | Investment (Project 2 mandate) |
|---|---|---|
| Risk-free rate | 5.11% (10-yr Treasury, Sep 23, 2026) | 5.26% (DGS10 as known on Sep 30, 2026) |
| Equity premium | 5.0% × beta 1.09 | 3.5% (beta 1 for every stock) |
| ACN's return at fair value | **Ke = 10.56%** | **8.76%** |

Gap: **1.80 points**. The test checks that the system detects and measures it, and re-runs the decision under each way of removing it:

| Reconciliation | Value low / base / high | ACN weight low / base / high | Hold/no-hold answer changes? |
|---|---|---|---|
| As built (each component keeps its own premium) | $197.17 / $214.73 / $227.49 | 0% / 0% / 0% | — |
| Mandate uses the DCF's Ke for ACN | $197.17 / $214.73 / $227.49 | 0% / 0% / 6% | **Yes** |
| DCF uses the mandate's yield and premium (WACC 8.72%) | $243.94 / $266.00 / $282.17 | 6% / 8% / 8% | **Yes** |

What the system cannot establish by itself: which premium is right. The as-built "hold no ACN" answer depends on it. [Brandon: your judgment and how the memo handles it.]

**(2) Failure of a shared input: the ACN price.** Both components use the same price (the DCF's WACC weights; the mandate's value-gap return). `integration.run()` refuses a price that is non-positive or not a number, or that is dated before the 10-K behind the valuation was public (2026-10-16, a look-ahead). Tested with 2026-09-30, 2026-10-15, 0, a negative price, None and a text value; the filing-day price is accepted.

## 3. The load-bearing AI component

| Item | Value |
|---|---|
| File and function | `app/ai/guidance.py`, `extract_guidance()`; guard `guard()`; mapping `drivers_from_guidance()`; client `app/ai/genai_client.py`, `chat()` |
| Tool, model, version | Purdue GenAI Studio API, `gemma4:26b-a4b` [confirm the exact version string the API reports; it is saved in each record's `model` field] |
| Source document | Accenture Q4 FY2026 earnings release, 8-K Ex. 99.1, filed 2026-10-01 (`data/raw/sec_acn_8k_2026-10-01/`) |
| What it does that code cannot | Picks the full-year, GAAP, local-currency guidance out of a release that states the outlook three times, with a first-quarter row (2%–6%) under the same label just above the full-year row (3%–6%). A label match takes the wrong one (`tests/test_ai_guidance.py::test_naive_label_match_picks_the_first_quarter_range`). |
| What it changes | FY2027 organic growth in the low / base / high cases, the base FY2027 operating margin, and the tax rate, which set the value range handed to the mandate |
| Guard on its output | Checked field by field (guard-v2): JSON schema and types; plausible bounds; low ≤ high; GAAP basis; the quote verbatim in the filing; every number inside its own quote; the quote under a full-year heading, not a quarter heading. **Field-level fallback** (my choice, 2026-12-03): a field with any error is not used, its human-verified value is used instead, and the run is labelled MIXED with the field named. A global error (not JSON, wrong fiscal year), or no model field passing, rejects the whole reply |
| Human-verified input it still needs | Inorganic contribution, 2%–2.5% (from the earnings call; not in the release) |
| Manual protocol (API down) | App mode "manual": the exact prompt is saved to `results/ai/manual_prompt.txt`; the pasted reply goes through the same guard |
| Saved evidence | Each live call writes `results/ai/guidance_<UTC time>.json` (prompt hash, source hash, raw reply, guard result); `guidance_cached.json` is the latest that passed |

### Material AI uses and dispositions

| Date | Tool and model | What the AI did | Disposition (accepted / corrected / rejected) | Evidence |
|---|---|---|---|---|
| 2026-12-03, 22:28 UTC | GenAI Studio web chat, gemma4:26b-a4b, prompt guidance-v1 (**manual protocol**: the API returned HTTP 401 for my key) | Extracted FY2027 guidance from the 8-K: growth 3%–6%, FX flat, tax 24.5%–26.5% and capex $900M, all with verbatim full-year quotes; **operating margin returned as null**, although the filing states 15.9%–16.1% | Guard-v1 rejected the whole reply; under guard-v2 the four passing fields are used and the margin falls back to my verified 16.0%. My disposition: [Brandon] | `results/ai/guidance_manual_7f25b96e48e3.json` (original), `..._guardv2.json` (re-checked, same reply) |
| 2026-12-08, 21:02 UTC | **Live API call**: Purdue GenAI Studio API, model reported as `gemma4:26b-a4b`, prompt guidance-v1, temperature 0, 1 attempt, 3.4 s | Same extraction as the manual run, field for field: growth 3%–6%, FX flat, tax 24.5%–26.5% and capex $900M correct with verbatim full-year quotes; **operating margin null again** | Guard-v2: four fields used, margin from my verified 16.0% (MIXED run). Values $197.17 / $214.73 / $227.49, unchanged. My disposition: [Brandon] | `results/ai/guidance_live_21db8ab4d56d_guardv2.json`; now the `guidance_cached.json` used by mode "cached" |
| 2026-12-03 | Claude Code (Anthropic) | Rebuilt the Edition B FCFF model; wrote the integration, the AI client and guard, and the tests | [Brandon] | `REUSED.md`, `docs/build-log.md` |
| 2026-12-03 | Claude Code (Anthropic) | Proposed the "value gap + dividend yield" return formula, then flagged that it keeps ACN out at any price | [Brandon: e.g. "rejected; switched to option B"] | `docs/build-log.md` |

### ✍️ Case where I challenged or corrected the AI (Brandon writes this)

> **Write this section yourself.** It must be a real case from your own review: what the AI produced, why you doubted it, what independent evidence you checked, and what you decided. Candidates you might look at (your choice; none is pre-written): the live gemma extraction (compare every number and quote with the filing yourself); the capex guide ($900M) that the extraction surfaces against the model's inferred 0.85% of revenue (about $645M in FY2027); or the return-formula correction in the build log.

- What the AI produced: [ ]
- Why I doubted it: [ ]
- Independent evidence I checked (source, page or line): [ ]
- What I decided, and what changed in the system: [ ]
- Date: [ ]

## 4. Limitations

[Filled in during the docs step.]

## 5. Locked Changed-Input Record

This is the capstone's own record, separate from Project 1's. The order is fixed:

1. **Close every AI tool.** Choose ONE input from the list (`.\.venv\Scripts\python.exe scripts\run_changed_input.py --list`), and put its name and new value in `records/changed_input.json`.
2. **Write Part 1 below yourself, with AI off.** Replace every `[WRITE HERE]`.
3. **Commit both files on their own, then push.** The commit time proves the prediction came first. Do not edit Part 1 after that commit.
4. Run `.\.venv\Scripts\python.exe scripts\run_changed_input.py`. It refuses to run if either file has uncommitted changes or Part 1 still has a `[WRITE HERE]`, and it records the commit hash.
5. Fill in Part 2 from the run output (`results/changed_input/`), then commit again.

### Part 1: prediction (human-authored, AI off, committed before the run)

- Written by: [WRITE HERE]
- Date and time written (local and UTC): [WRITE HERE]
- Every AI tool closed while writing (yes/no): [WRITE HERE]
- Input changed (name as in `--list`): [WRITE HERE]
- Old value, with units: [WRITE HERE]
- New value, with units: [WRITE HERE]
- Why this input (what question it answers for the committee): [WRITE HERE]
- Expected direction of each output (up / down / no change):
  - ACN value per share, low / base / high: [WRITE HERE]
  - ACN expected return in the mandate: [WRITE HERE]
  - ACN weight chosen, low / base / high: [WRITE HERE]
  - Entry price, low / base / high: [WRITE HERE]
- Expected rough size: [WRITE HERE]
- Mechanism, in my own words: [WRITE HERE]
- Expected decision effect (does the hold / no-hold answer change?): [WRITE HERE]

### Part 2: result (after the run; second commit)

- Prediction commit (hash, time, GitHub link): [from the run output]
- Run command, time and AI mode: [from the run output]
- Old → new value, with units: [from the run output]
- Actual change in each output (old → new): [from `results/changed_input/run_<time>.txt`]
- Direction correct? (each output): [ ]
- Size versus prediction: [ ]
- Actual decision effect: [ ]
- Failure diagnosis (if expectation and result diverge): [ ]

## 6. Cold run

[Filled in during the cold-run step.]
