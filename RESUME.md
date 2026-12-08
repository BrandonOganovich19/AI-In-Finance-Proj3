# Resume here: capstone status as of 2026-12-08 (evening)

Working notes for Brandon and the build assistant. Not a submission document. Due **2026-12-10**.

Repository: https://github.com/BrandonOganovich19/AI-In-Finance-Proj3 (public as of Dec 8; first commit `07d02a0`).
Working folder: `C:\Users\brand\Documents\Courses\AIFinance2026\BrandonOganovich\Project 3\fin43900-capstone`.
An older duplicate at `BrandonOganovich\fin43900-capstone` can be deleted (not yet done).

## Start again

```powershell
cd "C:\Users\brand\Documents\Courses\AIFinance2026\BrandonOganovich\Project 3\fin43900-capstone"
.\.venv\Scripts\python.exe -m pytest -q                      # expect 82 passed
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py # http://localhost:8501
```

To the assistant: read this file, `docs/cold-check.md`, `docs/build-log.md` and `MANIFEST.md` first.

## Status

| Step | Status |
|---|---|
| Audit; choices; integration; AI component | Done |
| Tests, incl. cross-component | Done: 82 pass |
| Cold run | Done on `07d02a0`: 7/7 (`results/cold_run_log.txt`). **Repeat on the frozen commit** |
| Docs | Written or scaffolded: README, MANIFEST, decision memo, validation and AI use, launch post, cold check, video outlines, transcript files |
| Locked Changed-Input Record | Machinery ready. **Waiting on Brandon's AI-off prediction commit** |
| Videos | Brandon |

## Brandon's remaining items (see `docs/cold-check.md`)

- [ ] Commit and push the Dec 8 docs (commit A), then the prediction (commit B) **on its own**.
- [ ] Locked Changed-Input Record: Part 1 (AI off) → commit B → the assistant runs it → Part 2.
- [ ] Decision memo: the action, conditions, triggers, committee ask, verdict on the system; the equity-premium judgment; the capex decision.
- [ ] Validation doc: dispositions; challenge-the-AI case; confirm the two statements.
- [ ] Launch post: the two `[Brandon]` slots.
- [ ] Videos 1–3 (`docs/video-outlines.md`), transcripts, MANIFEST links, durations and timestamps.
- [ ] Repo access (public now; make it private and add the team if you prefer). Check the videos open logged out.
- [ ] Final: the assistant repeats the cold run and secrets scan on the frozen commit; consistency check; Brightspace upload.

## Key results

- Values $197.17 / $214.73 / $227.49; at $229.68, ACN weight 0% in every case; entry prices $188.67 / $204.36 / $215.76.
- **Equity-premium contradiction:** DCF 10.56% vs mandate 8.76%. Either reconciliation puts ACN in (6%–8%).
- AI: live and manual runs agree; the margin is null both times and filled from the verified 16.0%.

## Gotchas

- Never paste the GenAI key into chat. PowerShell scripts are blocked (execution policy). git is GitHub Desktop's copy at `C:\Users\brand\AppData\Local\GitHubDesktop\app-3.6.4\resources\app\git\cmd\git.exe`.
- `.gitattributes` keeps `data/` byte-exact; don't remove it.
