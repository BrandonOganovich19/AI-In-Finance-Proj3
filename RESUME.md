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
| Locked Changed-Input Record | Done: prediction `56e4a0f`, run 21:45:56 UTC (`results/changed_input/`). **Brandon: the four Part 2 judgment lines, then commit C** |
| Videos | Brandon |

## Brandon's remaining items (see `docs/cold-check.md`)

- [x] Commit A `c2e8fe9`; commit B (prediction) `56e4a0f`; locked run done.
- [ ] Part 2: the four judgment lines; then commit C (Part 2, run output, build log, MANIFEST, cold check, RESUME).
- [ ] Decision memo: the action, conditions, triggers, committee ask, verdict on the system; the equity-premium judgment; the capex decision.
- [ ] Validation doc: dispositions; challenge-the-AI case; confirm the two statements.
- [ ] Launch post: the two `[Brandon]` slots.
- [ ] Videos 1–3 (`docs/video-outlines.md`), transcripts, MANIFEST links, durations and timestamps.
- [ ] Repo access (public now; make it private and add the team if you prefer). Check the videos open logged out.
- [ ] Final: the assistant repeats the cold run and secrets scan on the frozen commit; consistency check; Brightspace upload.

## Key results

- Values $197.17 / $214.73 / $227.49; at $229.68, ACN weight 0% in every case; entry prices $188.67 / $204.36 / $215.76.
- **Equity-premium contradiction:** DCF 10.56% vs mandate 8.76%. Either reconciliation puts ACN in (6%–8%).
- AI: the v1 live and manual runs agree, with the margin null both times. Prompt v2 (adopted Dec 8) extracts every field; cached mode replays the v2 run. 85 tests pass.
- Still open for Brandon: Part 2's four lines (the run IS complete, commit `73d929d`); the challenge case after checking the 8-K yourself; the ChatGPT/Codex model, version and dates and the v2 disposition; memo line 14 and a source for the Dec 17 date; the launch-post scaffold note; videos.

## Gotchas

- Never paste the GenAI key into chat. PowerShell scripts are blocked (execution policy). git is GitHub Desktop's copy at `C:\Users\brand\AppData\Local\GitHubDesktop\app-3.6.4\resources\app\git\cmd\git.exe`.
- `.gitattributes` keeps `data/` byte-exact; don't remove it.
