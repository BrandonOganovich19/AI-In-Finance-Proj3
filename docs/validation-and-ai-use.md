# Validation and AI use

**AI use:** I used Claude Code to help build and test the system and draft documents, and ChatGPT/Codex to help review the repository and revise the written analysis. Inside the system, Purdue GenAI Studio’s `gemma4:26b-a4b` extracts Accenture’s FY2027 guidance from its earnings release. A guard checks the extracted information before it can affect the valuation.

**Ownership and purpose:** The analysis and final decisions are mine, Brandon Oganovich. This project is for education, not investment advice. The retirement client is fictional.

> Text in square brackets is for you to write or confirm. Everything else is drawn from the code, the data card and the saved outputs.

## 1. Sources and as-of boundary

Full data card, with source, retrieval date, transformation, SHA-256 hashes and known gaps: [`data/SOURCES.md`](../data/SOURCES.md).

| Material input | Source | As of | Used by |
|---|---|---|---|
| Opening balance sheet, FY2026 revenue, shares | Accenture FY2026 Form 10-K, SEC EDGAR, accession 0001467373-26-000049 (raw pages in `data/raw/`) | Aug 31, 2026 (filed Oct 16, 2026) | Corporate |
| FY2027 guidance (growth, FX, margin, tax, capex) | Accenture Q4 FY2026 earnings release, 8-K Ex. 99.1 (`data/raw/sec_acn_8k_2026-10-01/`) | Oct 1, 2026 | AI component → corporate |
| Inorganic contribution, 2%–2.5% | Q4 FY2026 earnings call (Edition B, human-verified; not in the release) | Oct 1, 2026 | Corporate |
| Edition B drivers, cost of capital | `ACN-EditionB.md`, Project 1 @ 8e39171; four conventions inferred from Lab 10 (`REUSED.md`) | Oct 18, 2026 | Corporate |
| ACN price, $229.68 | StockAnalysis close (Edition B); Yahoo close cross-check $229.68 | Oct 16, 2026 | Both (shared input) |
| ETF and ACN month-end prices | Yahoo Finance `adjclose` (Project 2; ACN added) | Oct 2021 – Sep 30, 2026 | Investment |
| 10-yr Treasury yield, 5.26% | ALFRED vintage DGS10 (Project 2) | Observed Sep 29, known Sep 30, 2026 | Investment |

**As-of boundary and mixed-time flag:** valuation date Aug 31, 2026; price Oct 16, 2026 (the first close with the 10-K public); risk data through Sep 30, 2026. The mix was chosen deliberately, and the app and the visible output flag it. A price dated before Oct 16 is refused (look-ahead).

**Not repaired, only disclosed:**
- Yahoo's dividend list omits two $1.63 ACN dividends (Oct 2025, Jan 2026).
- The ETF price files and the ACN file were downloaded on different days, so their price levels are on different adjustment bases; the monthly returns are unaffected.

**Licensing and privacy:** SEC filings are public records. Yahoo data is used for education only. There is no personal data, and the client is fictional.

## 2. Tests and results

`.\.venv\Scripts\python.exe -m pytest -q`: **85 passed** (2026-12-09, Python 3.13.15, Windows 11). The same 85 passed in the final cold run from a fresh clone of commit `a2033a2` (§6).

| File | Tests | What they establish |
|---|---|---|
| `tests/test_acn_fcff.py` | 20 | **Known answers:** the rebuilt DCF reproduces every Edition B memo number to the cent ($197.17 / $214.73 / $227.49, PV of FCFF $35,440.0M, PV of terminal value $90,525.8M, EV, equity, all 9 grid cells, reverse DCF 4.96%, WACC 10.10%). Every year balances; terminal growth ≥ WACC is refused; the 10-K must tie; the Lab 10 engine is byte-identical and still gives its own $182.00 |
| `tests/test_integration.py` | 13 | The Project 2 engine and data are byte-identical. **Known answer:** with ACN made unattractive, the sleeve reproduces Project 2's portfolio exactly. Every mandate limit holds, including the 8% issuer cap; the ACN weight never falls as the price falls; the entry price is the exact switch point; the handoff is material (a corporate driver moves the investment answer); mismatched dates are refused |
| `tests/test_ai_guidance.py` | 31 | **AI-output checks:** the guard rejects the Q1 range, invented quotes, numbers missing from their quote, an adjusted margin basis, bad types and missing fields. Field-level fallback works. A plain label match takes the wrong (Q1) number. A correct extraction reproduces Edition B's drivers. Fallback when the key is missing; manual protocol; the cache is re-checked and tamper-detected. Client: JSON-null retry with backoff, the key never leaks, rate limit ≤ 18 a minute. Prompt versions: v2 is the default, v1 is unchanged (hash-checked), and the saved v2 reply passes every field |
| `tests/test_cross_component.py` | 13 | The cross-component test, below |
| `tests/test_changed_input.py` | 8 | The Locked Changed-Input Record runner refuses unlocked or blank runs and resolves every input. It asserts on labels only, so no result is revealed before the prediction |

**Highest-risk claims and the tests aimed at them:**
1. *"The rebuilt model is Edition B."* Tested by the 20 known-answer checks.
2. *"ACN gets 0% at $229.68."* Tested by the known answer for the sleeve, the limit checks and monotonicity, then challenged by the premium reconciliations below.
3. *"The AI's numbers are the filing's numbers."* Tested by the verbatim-quote and period checks, run on two real gemma replies.

**Holdout / benchmark:** the mandate's answer without ACN equals Project 2's own optimiser; the DCF is benchmarked against the Edition B memo. [Optional: a second earnings release, such as FY2025's, as a holdout for the AI extractor; not done.]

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

What the system cannot establish by itself: which premium is right. The as-built "hold no ACN" answer depends on it. My judgment (decision memo §4): I would not automatically treat the DCF’s 10.56% required return as an expected return the portfolio will earn. I would provisionally keep the mandate’s 8.76% convention for portfolio comparisons while testing consistent assumptions across both components. The current no-hold result is not robust to this difference: the alternative reconciliations produce positive ACN allocations. That uncertainty supports waiting for a defensible reconciliation rather than choosing whichever assumption produces the preferred answer.

**(2) Failure of a shared input: the ACN price.** Both components use the same price (the DCF's WACC weights; the mandate's value-gap return). `integration.run()` refuses a price that is non-positive or not a number, or that is dated before the 10-K behind the valuation was public (2026-10-16, a look-ahead). Tested with 2026-09-30, 2026-10-15, 0, a negative price, None and a text value; the filing-day price is accepted.

## 3. The load-bearing AI component

| Item | Value |
|---|---|
| File and function | `app/ai/guidance.py`, `extract_guidance()`; guard `guard()`; mapping `drivers_from_guidance()`; client `app/ai/genai_client.py`, `chat()` |
| Tool, model, version | Purdue GenAI Studio API, model `gemma4:26b-a4b` (the exact string the API reported in the live record's `model` field; no further version is exposed); prompt version **guidance-v2** (adopted 2026-12-08; the Dec 3 and first Dec 8 runs used guidance-v1); guard version guard-v2 |
| Source document | Accenture Q4 FY2026 earnings release, 8-K Ex. 99.1, filed 2026-10-01 (`data/raw/sec_acn_8k_2026-10-01/`) |
| What it does that code cannot | Picks the full-year, GAAP, local-currency guidance out of a release that states the outlook three times, with a first-quarter row (2%–6%) under the same label just above the full-year row (3%–6%). A label match takes the wrong one (`tests/test_ai_guidance.py::test_naive_label_match_picks_the_first_quarter_range`). |
| What it changes | FY2027 organic growth in the low / base / high cases, the base FY2027 operating margin, and the tax rate, which set the value range handed to the mandate |
| Guard on its output | Checked field by field (guard-v2): JSON schema and types; plausible bounds; low ≤ high; GAAP basis; the quote verbatim in the filing; every number inside its own quote; the quote under a full-year heading, not a quarter heading. **Field-level fallback** (my choice, 2026-12-03): a field with any error is not used, its human-verified value is used instead, and the run is labelled MIXED with the field named. A global error (not JSON, wrong fiscal year), or no model field passing, rejects the whole reply |
| Human-verified input it still needs | Inorganic contribution, 2%–2.5% (from the earnings call; not in the release) |
| Manual protocol (API down) | App mode "manual": the exact prompt is saved to `results/ai/manual_prompt.txt`; the pasted reply goes through the same guard |
| Saved evidence | Every reply, pass or fail, is saved once as `results/ai/guidance_<origin>_<reply hash>_<guard version>.json` (prompt hash, source hash, raw reply, time, guard result); `guidance_cached.json` is the latest usable one |

### Material AI uses and dispositions

| Date | Tool and model | What the AI did | Disposition (accepted / corrected / rejected) | Evidence |
|---|---|---|---|---|
| 2026-12-03, 22:28 UTC | GenAI Studio web chat, gemma4:26b-a4b, prompt guidance-v1 (**manual protocol**: the API returned HTTP 401 for my key) | Extracted FY2027 guidance from the 8-K: growth 3%–6%, FX flat, tax 24.5%–26.5% and capex $900M, all with verbatim full-year quotes; **operating margin returned as null**, although the filing states 15.9%–16.1% | **Corrected.** The growth, foreign-exchange, tax, and capex fields passed the checks, but operating margin was missing. Under guard-v2, the system used the passing fields and substituted the verified 16.0% margin. | `results/ai/guidance_manual_7f25b96e48e3.json` (original), `..._guardv2.json` (re-checked, same reply) |
| 2026-12-08, 21:02 UTC | **Live API call**: Purdue GenAI Studio API, model reported as `gemma4:26b-a4b`, prompt guidance-v1, temperature 0, 1 attempt, 3.4 s | Same extraction as the manual run, field for field: growth 3%–6%, FX flat, tax 24.5%–26.5% and capex $900M correct with verbatim full-year quotes; **operating margin null again** | **Corrected.** The live run again omitted operating margin. The system used the verified fallback and labeled the result as a mixed run. The valuation stayed unchanged. | `results/ai/guidance_live_21db8ab4d56d_guardv2.json` |
| 2026-12-08, 21:55 UTC | **Live API call, prompt guidance-v2** (my specification), `gemma4:26b-a4b`, 1 attempt | Same release, same guard: **all five fields passed, including the operating margin** (15.9%–16.1%, GAAP, verbatim quote), which v1 had returned as null twice | **Accepted.** The December 8 run extracted all five fields successfully, including the 15.9%–16.1% GAAP operating margin with a supporting quote. Every field passed the existing guard. Keep the guard and fallback because one successful run does not establish reliability across other releases. Adopted v2 as the default on 2026-12-08. | `results/ai/guidance_live_promptv2_b0c026caafb3_guardv2.json`; now the `guidance_cached.json` used by mode "cached" |
| 2026-12-03 to 2026-12-08 | Claude Code desktop app (Anthropic), model Claude Opus 5.5 (`claude-opus-5-5`) | Audited Projects 1 and 2; rebuilt the Edition B FCFF model; wrote the integration, the AI client and guard, the checks, the tests and the scripts; drafted these documents | **Accepted, with limitations.** The repository records 82 passing tests and a successful clean run. Those checks support accepting the implementation, but they do not settle the financial assumptions or justify approving the system for investment decisions. | `REUSED.md`, `docs/build-log.md` |
| 2026-12-03 | Claude Code, Claude Opus 5.5 | Proposed the "value gap + dividend yield" return formula, then flagged that it keeps ACN out at any price | **Rejected.** It did not provide a consistent return comparison with the mandate’s stock funds. It was replaced with the mandate equity return plus the annualized valuation gap, with dividends already included in the equity-return assumption. | `docs/build-log.md` |
| 2026-12-08 | Claude Code, Claude Opus 5.5 | Found the equity-premium contradiction (DCF 10.56% vs mandate 8.76%) and showed that it can flip the call | **Accepted.** The calculations show a 1.80-percentage-point difference between the two return assumptions, and the alternative reconciliations change the allocation. This is a material issue that needs to be resolved. | §2; `app/checks.py` |
| 2026-12-08 | OpenAI ChatGPT/Codex, GPT-6-based agent; exact displayed model/version not verified | Helped review the repository and revise the written analysis: my memo answers, these dispositions, the limitation wording, and the prompt v2 specification | **Accepted with corrections.** Used to review repository evidence and revise written analysis. Drafts were updated when completed results became available, and unverified claims about personal review or model version were not treated as facts. Note: one ChatGPT/Codex draft of the Locked Changed-Input prediction was not used; the recorded prediction is my own, AI off (build log) | `docs/build-log.md` |

### Case where I challenged or corrected the AI

- What the AI produced: Both Gemma runs under prompt v1 (the manual run on December 3 and the live run on December 8, 2026) returned `null` for FY2027 operating margin.
- Why I doubted it: The missing AI field deserved checking because `null` does not prove the guidance was absent.
- Independent evidence I checked (source, page or line): I inspected the saved filing myself on December 8, 2026 (`data/raw/sec_acn_8k_2026-10-01/q4fy26earnings8-kexhibit.htm`, Accenture 8-K Exhibit 99.1, filed October 1, 2026). Under Business Outlook → Full Year Fiscal 2027 Outlook, it states an operating-margin range of 15.9%–16.1%. The filing confirms an extraction omission.
- What I decided, and what changed in the system: Reject the missing field, retain the verified 16.0% midpoint, and accept prompt v2’s extraction after validation. In the system: guard-v2 field-level fallback (December 3), prompt v2 written to my specification, compared with v1, and adopted as the default (December 8).
- Date: December 8, 2026.

## 4. Limitations

Each limitation is listed with the action it calls for. Reviewed by Brandon on 2026-12-08: all 11 kept, five reworded.

| # | Limitation | Evidence | Action it calls for |
|---|---|---|---|
| 1 | **The equity premium is unresolved.** The DCF requires 10.56%; the mandate credits 8.76%. Either reconciliation puts ACN in the portfolio | §2 cross-component test | The system can't settle "hold none" by itself; the memo must state which premium is used and why, with a trigger. Decided in memo §4: keep the mandate's 8.76% provisionally; wait for a defensible reconciliation |
| 2 | **Terminal value is 71.9% of the base-case EV.** ±1 point of WACC moves the base value from $188.56 to $249.48 | `results/acn_fcff_output.txt` grid | Treat the range, not the point; trigger on dated inputs |
| 3 | **Capex guidance disagrees with the model.** The 8-K guides $900M; the model uses 0.85% of revenue (about $645M in FY2027, inferred from Lab 10) | AI extraction; `REUSED.md` | **Required revision, not yet made:** change the FY2027 input to the $900M guidance, keep the original version for comparison, and disclose it, before the system is approved (memo §4) |
| 4 | **The Edition B model is a reconstruction.** The original file was never saved; four conventions are inferred. They match every memo number to the cent | `REUSED.md`; 20 tests | Disclosed as a repair |
| 5 | **Mixed-time inputs:** valuation Aug 31, risk Sep 30, price Oct 16, 2026 | Data card | Flagged on screen; refresh before any real use |
| 6 | **Short risk window:** 59 monthly returns, which include 2022. ACN volatility 35.0%; the bad-year loss assumes a normal distribution | Project 2 limits | The 10% bad-year loss limit is checked against a model estimate (normal distribution, 59 months of data), not a guarantee of the worst year |
| 7 | **The AI left out the operating margin under prompt v1** (null in both v1 runs) | `results/ai/` | The fallback to the verified 16.0% preserves a usable input but does not fix an extraction failure. Prompt v2 extracted the margin correctly in its one live comparison run and was adopted; one run is not proof it always will, so the guard and fallback stay in place |
| 8 | **The inorganic contribution is not in the release.** It comes from the call transcript (human-verified) | §3 | Organic growth depends on a human input |
| 9 | **Yahoo omits two ACN dividends** | Data card | May affect measured returns and risk; the effect has not been quantified; disclosed |
| 10 | **The value-to-return convention is an assumption.** Five-year convergence and the mandate equity return are my judgment, and changing the return framework can change the allocation | Build log, Dec 3; §2 | The cross-component reconciliations show it does (0% → up to 8%); a documented return framework is required before approval (memo §1(b)) |
| 11 | **The system cannot know** whether Accenture meets its guidance, the right equity premium, the client's true risk tolerance, or tax and account effects | — | Monitoring triggers in memo §1(a): price review at $204.36 / $188.67; organic growth and Consulting book-to-bill at Q1 and Q2 FY2027 |

## 5. Locked Changed-Input Record

This is the capstone's own record, separate from Project 1's. The order is fixed:

1. **Close every AI tool.** Choose ONE input from the list (`.\.venv\Scripts\python.exe scripts\run_changed_input.py --list`), and put its name and new value in `records/changed_input.json`.
2. **Write Part 1 below yourself, with AI off.** Replace every `[WRITE HERE]`.
3. **Commit both files on their own, then push.** The commit time proves the prediction came first. Do not edit Part 1 after that commit.
4. Run `.\.venv\Scripts\python.exe scripts\run_changed_input.py`. It refuses to run if either file has uncommitted changes or Part 1 still has a `[WRITE HERE]`, and it records the commit hash.
5. Fill in Part 2 from the run output (`results/changed_input/`), then commit again.

### Part 1: prediction (human-authored, AI off, committed before the run)

- Written by: Brandon Oganovich.
- Date and time written (local and UTC): 4:43 PM Eastern Standard Time
- Every AI tool closed while writing (yes/no): Yes
- Input changed (name as in `--list`): terminal_growth
- Old value, with units: 0.03, or 3% annual growth.
- New value, with units: 0.02, or 2% annual growth.
- Why this input (what question it answers for the committee): This tests how much the ACN recommendation depends on its long-term growth assumption. Since terminal value makes up about 72% of the base-case enterprise value, the committee should understand what happens if growth is lower than expected.
- Expected direction of each output (up / down / no change):
  - ACN value per share, low / base / high: Down in all three cases.
  - ACN expected return in the mandate: Down in all three cases.
  - ACN weight chosen, low / base / high: No change. I expect it to stay at 0% in all three cases.
  - Entry price, low / base / high: Down in all three cases.
- Expected rough size: I expect values per share and entry prices to fall by roughly 9%–10%. Annual expected returns should fall by about 1.8–2.0 percentage points. The existing sensitivity table shows the base-case value falling from $214.73 to $194.68 with this growth change, which is about a 9.3% decline.
- Mechanism, in my own words: Assuming slower long-term growth means ACN generates less cash in the years beyond the forecast. That lowers what the business is worth today. If the stock price stays the same while its estimated value falls, its expected return also falls. The mandate would then need a lower purchase price before ACN becomes attractive enough to hold.
- Expected decision effect (does the hold / no-hold answer change?): I don’t expect the hold/no-hold answer to change. The model already gives ACN a 0% weight in every case at $229.68. Lowering terminal growth would make ACN less attractive and lower the price at which the mandate would begin buying it.

### Part 2: result (after the run; second commit)

*The facts below were filled from the run output. The four judgment lines at the end are Brandon's.*

- Prediction commit (hash, time, GitHub link): `56e4a0f7d5dd137ecf57e5057d70756fd31a9e33`, committed 2026-12-08 16:45:20 EST (21:45:20 UTC), pushed before the run: https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/commit/56e4a0f7d5dd137ecf57e5057d70756fd31a9e33
- Run command, time and AI mode: `.\.venv\Scripts\python.exe scripts\run_changed_input.py`, 2026-12-08 21:45:56 UTC (36 seconds after the prediction commit), Python 3.13.15, AI mode **off** (human-verified drivers). Output: `results/changed_input/run_20261208T214556Z.txt` and `.json`
- Old → new value, with units: `terminal_growth` 0.03 → 0.02 (3.0% → 2.0% a year; WACC unchanged at 10.10%)
- Actual change in each output (old → new):

  | Output | Low | Base | High |
  |---|---|---|---|
  | ACN value per share | $197.17 → $178.89 (−9.27%) | $214.73 → $194.68 (−9.34%) | $227.49 → $206.10 (−9.40%) |
  | ACN expected return in the mandate | 5.75% → 3.88% (−1.87 pts) | 7.42% → 5.51% (−1.92 pts) | 8.57% → 6.62% (−1.95 pts) |
  | ACN weight chosen | 0% → 0% | 0% → 0% | 0% → 0% |
  | Entry price | $188.67 → $171.95 (−8.86%) | $204.36 → $186.17 (−8.90%) | $215.76 → $196.45 (−8.95%) |
  | Portfolio expected return | 7.31% → 7.31% | 7.31% → 7.31% | 7.31% → 7.31% |

  Hold / no-hold: no ACN in any case, before and after. The equity-premium gap (1.80 points) is unchanged.
- Direction correct? (each output): Every predicted direction was correct: values, expected returns, and entry prices fell in all three cases, while ACN weights stayed at 0%.
- Size versus prediction: Values fell 9.27%–9.40% and expected returns fell 1.87–1.95 percentage points, within the predicted ranges. Entry prices fell 8.86%–8.95%, slightly below the predicted 9%–10%.
- Actual decision effect: No change. The mandate held no ACN before or after the change, and portfolio expected return remained 7.31%.
- Failure diagnosis (if expectation and result diverge): Only the entry-price size estimate diverged slightly. Entry prices are recalculated with price-dependent WACC weights, so they do not fall in exactly the same proportion as values calculated at the original price.

## 6. Cold run

`scripts/cold_run.py` repeats the README literally, from a fresh clone of GitHub into a new temporary folder, with a fresh Python 3.13 virtual environment and **no API key**. Log: [`results/cold_run_log.txt`](../results/cold_run_log.txt).

| Run | Commit | Result | First failure |
|---|---|---|---|
| 2026-12-08, 21:24 UTC | `07d02a0` | **7/7 steps passed:** clone, venv, install, 82 tests, visible output ($197.17 / $214.73 / $227.49), app health check, secrets scan | None in this run |
| 2026-12-09, 20:46 UTC | `0e1eb43` | 4/5 steps: clone, venv and install passed; **tests 84 passed, 1 failed** (log: `results/cold_run_log_2026-12-09_first_failure.txt`) | **First failure:** `test_locked_run_refuses_while_the_record_is_blank_or_unlocked` assumed the Locked Changed-Input Record was blank or uncommitted. In a clean clone it is complete and committed, so the runner correctly ran. A test defect, not a system defect. **Resolution:** the test now uses a temporary blank record and a non-git folder; 85 pass in a clean clone of `0e1eb43` with the fix |
| 2026-12-09, 20:54 UTC | `a2033a2` | **8/8 steps passed:** clone, checkout, venv, install, **85 tests**, visible output, app health check, secrets scan (9 commits). Log: `results/cold_run_log.txt` | None |

**First failures found during development, and how they were resolved** (build log):
1. **Dec 3:** the fresh venv had no `tzdata`, so the ACN download crashed with `ZoneInfoNotFoundError`. Fixed by pinning `tzdata==2026.6`.
2. **Dec 8, before the first commit:** git on Windows would rewrite line endings in `data/` on clone, changing the bytes and breaking the hash tests. Fixed with `.gitattributes` (`data/** -text`).

[Optional, recommended: a classmate follows the README on their own machine; record their first failure here.]
