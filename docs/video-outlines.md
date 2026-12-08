# Video outlines (three distinct videos)

Planning notes for recording; not a submission item. Each video has a different audience, so they shouldn't repeat each other:
- **Video 1:** your instructor, on *process*.
- **Video 2:** a technical reviewer, on *how it works and how it's checked*.
- **Video 3:** the committee, on *the decision*.

All numbers come from `results/integration_output.txt`. `[Brandon: …]` marks your own conclusions or reflections. Face on camera; YouTube Unlisted or Public; captions on.

**Every video opens with the two statements (about 15 seconds):**
> "I used Claude Code to help build and test the system and draft documents, and ChatGPT/Codex to help review the repository and revise the written analysis. Inside the system, Purdue GenAI Studio's gemma4 model extracts Accenture's FY2027 guidance from its earnings release, and a guard checks it before it can affect the valuation. The analysis and final decisions are mine. This project is for education, not investment advice, and the retirement client is fictional."

## Video 1: How I built it with AI (≤ 6:00)

| Time | Section | Show | Say (facts from `docs/build-log.md`) |
|---|---|---|---|
| 0:00 | Two statements | Face | As above |
| 0:15 | The task and my rules for the AI | `README.md` top | Join Project 1 (ACN valuation) and Project 2 (retirement mandate); small steps; AI never writes my prediction or conclusions |
| 0:45 | Audit surprise | Build log, Dec 3 | The Edition B FCFF model file was never saved; I chose to rebuild it as a disclosed repair; it matched every memo number to the cent |
| 1:45 | A correction I made | Build log, return formula | The AI offered "value gap + dividend yield"; it would have kept ACN out at any price; I switched to option B. [Brandon: why] |
| 2:45 | The AI component, and when it failed | `results/ai/` | Expired key (401) → manual protocol → new key → live run. The margin was missing in both v1 runs; the guard caught it; I chose field-level fallback; my prompt v2 then extracted it, and I adopted v2 |
| 4:00 | Failures the tests caught | Build log | `tzdata` missing in a fresh venv; line endings would have broken the data hashes; the entry price first ignored the WACC feedback |
| 4:45 | My challenge-the-AI case | `docs/validation-and-ai-use.md` §3 | [Brandon] |
| 5:30 | What I'd do differently | Face | [Brandon] |

## Video 2: Technical overview (≤ 10:00)

| Time | Section | Show | Say |
|---|---|---|---|
| 0:00 | Two statements | Face | As above |
| 0:20 | Architecture and data flow | README diagram | Corporate → handoff → investment; reused engines byte-identical, checked by hash |
| 1:20 | Data and as-of boundary | `data/SOURCES.md` | 10-K and 8-K from SEC, raw pages saved; Yahoo prices; ALFRED yield vintage; mixed-time flag; two Yahoo dividends missing |
| 2:20 | Corporate component | `results/acn_fcff_output.txt` | Lab 10 engine rolled to the FY2026 10-K; FCFF formula; bridge; low / base / high $197.17 / $214.73 / $227.49; terminal value 71.9% of EV |
| 3:30 | Handoff and investment component | `app/integration.py`, `acn_sleeve.py` | Expected return = 8.76% + (V/P)^(1/5) − 1; ACN capped at 8%; growth-first optimiser; entry prices re-value at each price |
| 4:45 | AI component and guard | App mode "cached", the expander | Why plain code can't do it (the Q1 row under the same label); verbatim-quote and full-year checks; field-level fallback; the live record |
| 6:15 | Cross-component test | App section 3; `tests/test_cross_component.py` | 10.56% vs 8.76%; both reconciliations put ACN in; shared-price look-ahead refused |
| 7:30 | Tests and cold run | Terminal: `pytest -q`; `results/cold_run_log.txt` | 82 tests (known answers, failures, AI checks); cold run 7/7 from a fresh clone |
| 8:30 | Locked Changed-Input Record | §5 | My AI-off prediction commit, then the run. [Brandon: the result in one line] |
| 9:15 | Limits | §4 | Top three limits and the action each one calls for |

## Video 3: Committee presentation (≤ 8:00). Opens with the system running live

| Time | Section | Show | Say |
|---|---|---|---|
| 0:00 | Two statements | Face | As above |
| 0:15 | **Live system** | Terminal: `.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py`; browser at localhost:8501 | The page loads; the value range; the handoff; the ACN weight 0% at $229.68; type $195 in the what-if and the weights change; back to $229.68 |
| 1:45 | The decision and the ask | Memo §1 | [Brandon: the recommendation, its conditions, the committee ask] |
| 3:00 | Evidence | Memo §3 table | Values against the price; entry prices $188.67 / $204.36 / $215.76 against Edition B's $197 trigger |
| 4:15 | What the system can't establish | App section 3 | The equity-premium contradiction. [Brandon: how you handle it] |
| 5:30 | Reversal triggers and monitoring | Memo §5 | [Brandon] |
| 6:30 | The verdict on the system: approve / revise / defer / reject | Memo §1(b) | [Brandon] |
| 7:30 | Close | Face | The ask, once more |

**Before recording Video 3:** close other apps, start the app once beforehand so the first load is quick, and keep the GenAI key out of view (don't open the Windows environment-variable screen).
