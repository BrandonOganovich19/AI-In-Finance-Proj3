# Resume here: capstone status as of 2026-12-03 (evening)

Working notes for Brandon and the build assistant, so work can pick up without losing context. Not a submission document. Due **2026-12-10**.

**This folder (`Project 3/fin43900-capstone`) is the working copy.** The older copy at `BrandonOganovich/fin43900-capstone` couldn't be moved because a terminal tab was holding it open. It is identical (48 files checked by hash) and can be deleted once that tab is closed.

## Start again

```powershell
cd "C:\Users\brand\Documents\Courses\AIFinance2026\BrandonOganovich\Project 3\fin43900-capstone"
.\.venv\Scripts\python.exe -m pytest -q                      # expect 61 passed
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py # http://localhost:8501
```

If `.venv` is missing: `py -3.13 -m venv .venv`, then `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`.

To the assistant: read this file, `docs/build-log.md`, `REUSED.md` and `data/SOURCES.md` first.

## Where things stand

| Order step | Status |
|---|---|
| 1. Audit | Done (see build log). Project 1 repo: github.com/BrandonOganovich19/FIN43900-Project-1 @ 8e39171. Project 2 repo: github.com/BrandonOganovich19/AI_In_Finance_Purdue_Proj2 @ d03e98c |
| 2. Confirm choices | Done: (a) the Edition B value range goes to the Project 2 near-retiree mandate as an ACN sleeve capped at 8% (Lab 13 issuer limit); (b) the AI extracts FY2027 guidance from the 8-K earnings release |
| 3. Minimal end-to-end | Done: `app/integration.py`, `streamlit_app.py` |
| 4. AI component and guard | Done. Manual protocol run on Dec 3; **live API run on Dec 8, 21:02 UTC** (new key works). Both runs return the margin as null; the field-level guard uses the other fields |
| 5. Tests | Done: 74 pass. The cross-component test found that **the equity-premium contradiction (Ke 10.56% vs 8.76%) can flip the call**; the shared-price look-ahead guard is added (Dec 8) |
| 6. Locked Changed-Input Record | Machinery ready (Dec 8): template in section 5 of `docs/validation-and-ai-use.md`, `records/changed_input.json`, `scripts/run_changed_input.py`. **Waiting on Brandon:** connect this folder to the GitHub repo, then write the prediction (AI off), commit it, push, and run |
| 7. Cold run | Not started (a fresh venv at the new location already passes 61 tests) |
| 8. Docs | Stubs: `README.md`, `docs/validation-and-ai-use.md`, `docs/build-log.md`. Still to write: `docs/decision-memo.md`, `docs/launch-post.md`, `MANIFEST.md`, transcripts, cold-check checklist |

## Key results so far (all reproducible from code)

- Edition B FCFF DCF rebuilt as a disclosed repair: $197.17 / $214.73 / $227.49. Every memo checkpoint matches to the cent.
- At $229.68 the mandate gives ACN **0%** in the low, base and high cases.
- Entry prices (re-valuing ACN at each price): **low $188.67, base $204.36, high $215.76**. This differs from Edition B's INITIATE trigger of "about $197": that clears the base case but not the low case. Brandon to interpret.
- AI run (manual protocol, gemma4:26b-a4b, 2026-12-03 22:28 UTC): 4 of 5 fields correct; **operating margin returned as null**. Under the field-level guard, growth, FX and tax come from the AI and the margin from the human-verified file. Values are unchanged.

## Decisions Brandon made (dated 2026-12-03)

1. Rebuild the missing FCFF model and disclose it as a repair.
2. Confirm choices (a) and (b) above.
3. User = the Project 2 near-retiree committee. As-of: price Oct 16, 2026; risk data through Sep 30, 2026 (flagged as mixed-time).
4. Convergence horizon = 5 years.
5. Return convention **B**: ACN return = mandate equity return (10-yr yield + 3.5%) + (value/price)^(1/5) − 1. Option A was rejected after the assistant flagged that it keeps ACN out at any price.
6. Manual protocol for the AI while the key fails.
7. **Field-level fallback** in the guard (not all-or-nothing).

## Open decisions and to-dos for Brandon

- [ ] **Capex discrepancy:** the 8-K guides $900M of P&E additions (about 1.19% of FY2027 revenue); the rebuilt model uses 0.85% (about $645M, the inferred Lab 10 convention). Change the model, or disclose the gap?
- [ ] **Equity-premium contradiction:** decide how the memo handles it: which premium you believe, or present it as what the system cannot establish, with a trigger. Either reconciliation puts ACN in the portfolio.
- [ ] **Challenge-the-AI case:** write it in `docs/validation-and-ai-use.md` (candidate: the missing margin).
- [ ] **Dispositions** for each AI use in `docs/validation-and-ai-use.md`.
- [x] GenAI key: a new key was saved and works (checked 2026-12-08).
- [ ] Optional: a prompt v2 with a general rule for the margin basis (the margin is null in both runs). Your call; any change must be logged as a new prompt version.
- [ ] **Create the GitHub repo** for this folder and make the commits yourself (git is available through GitHub Desktop).
- [ ] Locked Changed-Input Record: write the AI-off prediction yourself, AI closed, and commit it before the run.
- [ ] Memo conclusions, the recommendation, and the approve/revise/defer/reject call for the system.

## Known problems and gotchas

- The first GenAI key returned HTTP 401 (Dec 3); the new key works (Dec 8). Never paste the key into chat; the code reads only the `GENAI_API_KEY` environment variable.
- PowerShell scripts are blocked by Windows' execution policy (left as is on purpose). Use `scripts/set_genai_key.py` or the Windows environment-variable screen instead.
- git is not on PATH. GitHub Desktop's copy is at `C:\Users\brand\AppData\Local\GitHubDesktop\app-3.6.4\resources\app\git\cmd\git.exe`.
- Yahoo's dividend list omits two $1.63 ACN dividends (Oct 2025, Jan 2026). Recorded in `data/SOURCES.md`, not patched.
- `.claude/launch.json` (ignored by git) was for the assistant's preview; not needed.
