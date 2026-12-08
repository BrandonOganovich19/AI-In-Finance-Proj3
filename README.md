# Integrated Financial Analysis System: Accenture valuation → retirement mandate

**AI use:** I built this system with Claude (Anthropic, Claude Code desktop app) as a coding assistant. Inside the system, Purdue GenAI Studio's `gemma4:26b-a4b` extracts Accenture's FY2027 guidance from its earnings release (`app/ai/guidance.py`, `extract_guidance()`); a guard checks every number against the filing before it can change the valuation.

**Ownership and purpose:** The analysis and the decision are mine (Brandon Oganovich). This is education, not investment advice. The retirement client is fictional.

> README stub: the full README is written in the docs step. These steps already work.

## Run it (Windows PowerShell, Python 3.13)

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

The browser opens at http://localhost:8501. No API key or internet connection is needed for the valuation and the mandate: all data is in `data/`. AI modes "off", "cached" and "manual" work without a key.

Optional, for AI mode "live": save your own Purdue GenAI Studio key as a user environment variable with a hidden prompt, then open a new terminal. Never put the key in a file in this folder.

```powershell
.\.venv\Scripts\python.exe scripts\set_genai_key.py
```

Run the tests:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Read the results without running anything: `results/acn_fcff_output.txt` (valuation) and `results/integration_output.txt` (handoff and mandate decision).

## Where the integration is

| Step | Code |
|---|---|
| Corporate: Edition B FCFF DCF, low/base/high value per share | `app/corporate/acn_fcff.py`, `valuation_range()` |
| Handoff: value range, valuation date, price | `app/integration.py`, `run()` |
| Investment: ACN sleeve in the Project 2 near-retiree mandate, capped at 8% | `app/investment/acn_sleeve.py`, `evaluate()` |

Reused and repaired work: [REUSED.md](REUSED.md). Data sources and as-of dates: [data/SOURCES.md](data/SOURCES.md).
