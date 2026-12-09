# Integrated Financial Analysis System: Accenture valuation → retirement mandate

**AI use:** I used Claude Code to help build and test the system and draft documents, and ChatGPT/Codex to help review the repository and revise the written analysis. Inside the system, Purdue GenAI Studio’s `gemma4:26b-a4b` extracts Accenture’s FY2027 guidance from its earnings release. A guard checks the extracted information before it can affect the valuation.

**Ownership and purpose:** The analysis and final decisions are mine, Brandon Oganovich. This project is for education, not investment advice. The retirement client is fictional.

FIN 43900 capstone. Python 3.13 · Streamlit · tested on Windows 11.

## The decision

| Item | Value |
|---|---|
| Intended user | The investment committee for the Project 2 near-retiree mandate (fictional client, about 8 years to retirement, $500,000) |
| Action | Should the mandate hold an Accenture (NYSE: ACN) sleeve of 0%–8%, and at what price would it start to? |
| Horizon | Decision as of October 16, 2026; monitored through Q2 FY2027 results, around March 2027 (a historical decision framework, prepared afterward) |
| Constraints | Long-only; stocks ≤ 65%; any one fund ≤ 40%; T-bill reserve ≥ 5%; 1-in-20 bad-year loss ≤ 10%; turnover > 25% a year needs approval; **ACN ≤ 8%** (Lab 13 single-issuer limit) |
| Committee ask | Approve a 0% ACN allocation for now, with reconsideration at the stated price and earnings checkpoints after the model revisions are complete. |
| The second decision | Approve, revise, defer or reject **this system** for decision use: **Revise** before approving it for decision use. It connects valuation to portfolio constraints and makes the assumptions visible. However, changing how the equity-return assumptions are reconciled changes the investment decision, and the capex input does not match company guidance. Those issues are material. |

**Result in one line (system output, not the decision):** at $229.68 the mandate gives ACN **0%** in the low, base and high valuation cases. The highest prices at which ACN starts to earn a weight are **$188.67 / $204.36 / $215.76**. A cross-component check shows that this answer depends on which equity premium is right (see below).

## Edition A → Edition B → this system

| | Edition A (Sep 3, 2026) | Edition B (Oct 18, 2026) | Capstone (this repository) |
|---|---|---|---|
| Method | Forward P/E cross-check; no DCF | Five-year FCFF DCF, scenarios, reverse DCF | Edition B DCF (rebuilt, disclosed as a repair) passed into the Project 2 mandate |
| Result | WATCH-DEFER, undated triggers | WATCH-DEFER; value $197.17 / $214.73 / $227.49; dated triggers | The mandate holds 0% ACN at $229.68; entry prices by case; premium contradiction found |
| Question answered | Is ACN cheap? | What is ACN worth? | Does ACN belong in this client's portfolio, at what size and price? |

Neither edition is submitted. Edition A is `ACN-2026-09-03.md` (the original; not `Project1_EditionA_ACN.md`, a later rewrite). Edition B is `ACN-EditionB.md` in [FIN43900-Project-1 @ 8e39171](https://github.com/BrandonOganovich19/FIN43900-Project-1/tree/8e39171a32bc05cf2ed11830b072e7077e73382c).

## Run it (a stranger, Windows PowerShell)

Needs **Python 3.13** and **Git**. No account, API key or internet connection is needed after install; all data is in `data/`.

```powershell
git clone https://github.com/BrandonOganovich19/AI-In-Finance-Proj3.git
cd AI-In-Finance-Proj3
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

The browser opens at http://localhost:8501. Read the page from top to bottom:
- **0. Drivers used in this run:** where the FY2027 drivers came from.
- **1. Corporate component:** the value range.
- **Handoff.**
- **2. Investment component:** the ACN sleeve.
- **3. Cross-component checks.**
- **Recommendation.**

Use the sidebar to change the ACN price (a what-if) and the AI mode.

**AI modes**, all of which work without a key except "live":

| Mode | What it does |
|---|---|
| `off` | Human-verified drivers only |
| `cached` | Replays the saved, guarded AI extraction (`results/ai/guidance_cached.json`) |
| `live` | Calls GenAI Studio now. Needs your own key in the environment variable `GENAI_API_KEY`: run `.\.venv\Scripts\python.exe scripts\set_genai_key.py` (hidden prompt), then open a new terminal. Never put the key in a file here |
| `manual` | The documented fallback when the API fails: download the exact prompt, run it in GenAI Studio's web chat, and paste the reply. The same guard checks it |

**Tests:** `.\.venv\Scripts\python.exe -m pytest -q` (85 tests).
**Cold run** (fresh clone, fresh venv, every step logged): `.\.venv\Scripts\python.exe scripts\cold_run.py` → `results/cold_run_log.txt`.

## Read the results without running anything

| File | What it shows |
|---|---|
| [`results/integration_output.txt`](results/integration_output.txt) | **Visible output:** inputs, as-of dates, the handoff, ACN weight and entry price by case, the cross-component checks |
| [`results/acn_fcff_output.txt`](results/acn_fcff_output.txt) | The valuation: opening balance sheet, projection, bridge, cases, WACC × growth grid, reverse DCF |
| [`results/ai/`](results/ai/) | Every AI reply with its prompt hash, source hash, time and guard result |
| [`results/cold_run_log.txt`](results/cold_run_log.txt) | The cold run |
| [`results/changed_input/`](results/changed_input/) | The Locked Changed-Input Record run (after my prediction commit) |

## Where each base requirement is

| # | Requirement | Where |
|---|---|---|
| 1 | The system runs | Steps above; `results/cold_run_log.txt` |
| 2 | Integration: corporate → investment, one material input | `app/corporate/acn_fcff.py` `valuation_range()` → `app/integration.py` `run()` → `app/investment/acn_sleeve.py` `evaluate()`. Material input: ACN value per share (low/base/high) with its valuation date and price. Reuse: [`REUSED.md`](REUSED.md) |
| 3 | Load-bearing generative-AI component | `app/ai/guidance.py` `extract_guidance()`; guard `guard()`; client `app/ai/genai_client.py` `chat()`; manual protocol in app mode "manual"; challenge case in `docs/validation-and-ai-use.md` §3 |
| 4 | Locked Changed-Input Record | `docs/validation-and-ai-use.md` §5; `records/changed_input.json`; `scripts/run_changed_input.py` |
| 5 | Cross-component test | `tests/test_cross_component.py`; `app/checks.py` |
| 6 | Two-part recommendation, limits, reversal triggers | [`docs/decision-memo.md`](docs/decision-memo.md) |
| 7 | Two statements | Top of this file, the memo, the app header, each video, `docs/launch-post.md` |

## How it fits together

```
data/acn_fy2026_10k.json (SEC 10-K) ─┐
data/acn_editionb_drivers.json ──────┼─► app/corporate/acn_fcff.py ──► value per share low/base/high
  ▲ FY2027 growth, margin, tax       │      (Lab 10 engine, unchanged)          │  + valuation date, price
  │                                  │                                          ▼  (app/integration.py)
app/ai/guidance.py (gemma4) ◄─ 8-K earnings release            app/investment/acn_sleeve.py
  guard → field-level fallback                                   (Project 2 engine, unchanged)
                                                                 ◄─ data/prices.csv, acn_prices.csv, DGS10
                                                                          │
                                         app/checks.py (premium contradiction, shared price) ◄┘
                                                                          ▼
                                                         streamlit_app.py · results/*.txt
```

Calculations are kept separate from the screens: `streamlit_app.py` only displays. Reused engines are byte-identical to Projects 1 and 2, and tests check their hashes.

## Repository map

| Path | Purpose |
|---|---|
| `app/corporate/` | `accenture_proforma.py` (Lab 10 engine, unchanged); `acn_fcff.py` (Edition B FCFF DCF, rebuilt) |
| `app/investment/` | `engine.py` (Project 2, unchanged); `acn_sleeve.py` (ACN sleeve) |
| `app/ai/` | `genai_client.py` (key, model check, rate limit, retries); `guidance.py` (the AI component) |
| `app/integration.py`, `app/checks.py` | The handoff; the cross-component checks |
| `data/` | Every input, with `SOURCES.md` (data card: source, as-of date, transformation, hash, gaps) |
| `docs/` | Decision memo, validation and AI use, build log, launch post, cold check, transcripts |
| `scripts/` | Price download, secrets scan, cold run, Locked Changed-Input Record runner, key setup |
| `tests/` | 85 tests: known answers, boundaries, failure cases, AI guard, cross-component |

## Limits

The system can't tell which equity premium is right (the DCF's 10.56% vs the mandate's 8.76%), and that choice can flip the answer. It also can't say whether Accenture will meet its guidance. Further limits:
- Terminal value is 71.9% of the base-case enterprise value.
- Risk comes from five years of monthly returns, and the inputs mix dates (Aug 31, Sep 30 and Oct 16, 2026).
- The Edition B model was rebuilt, with four conventions inferred from Lab 10.

Full list: `docs/validation-and-ai-use.md` §4.
