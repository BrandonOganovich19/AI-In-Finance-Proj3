# Resume here: capstone status as of 2026-12-08 (end of day)

Working notes for Brandon and the build assistant. Not a submission document. **Due 2026-12-10.**

Repository: https://github.com/BrandonOganovich19/AI-In-Finance-Proj3 (public). Latest pushed commit: `642b5f8` (Video Scripts).
Working folder: `C:\Users\brand\Documents\Courses\AIFinance2026\BrandonOganovich\Project 3\fin43900-capstone`.

## Start again

```powershell
cd "C:\Users\brand\Documents\Courses\AIFinance2026\BrandonOganovich\Project 3\fin43900-capstone"
.\.venv\Scripts\python.exe -m pytest -q                      # expect 85 passed
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py # http://localhost:8501 (needed live for Video 3)
```

To the assistant: read this file and `docs/build-log.md` first.

## Done

- System, integration, AI component (prompt v2 adopted), cross-component test, 85 tests, cold run 7/7 (on `07d02a0`).
- Locked Changed-Input Record: prediction `56e4a0f` → run 21:45:56 UTC → results `73d929d`; Part 1 and Part 2 complete.
- Memo, validation doc, README and launch post: complete (video links are not in the repo; they go on Brightspace).
- Video decks `docs/videos/video-1/2/3-slides.pptx`: **on this computer only** (`.gitignore`: `*.pptx`). Scripts `docs/videos/video-N-script.md` are on GitHub.

## Left for Dec 9 (Brandon)

1. Record Videos 1–3 (Video 3 opens on the live app), upload to YouTube (Unlisted or Public, captions on).
2. Done Dec 9: titles (Project 3 Video 1/2/3), durations (4:10 / 5:09 / 7:07); transcripts written from the scripts; no timestamps (Brandon's choice). Still needed: the date the repo and videos were checked while logged out. **The YouTube links go only in the Brightspace submission, not GitHub** (Brandon's choice, Dec 9).

## Then (assistant, then Brandon)

3. The assistant fills `MANIFEST.md` (titles, durations, timestamps) and `docs/transcript-video-1/2/3.txt`.
4. Brandon commits and pushes. The assistant runs `scripts/cold_run.py` and `scripts/scan_secrets.py` on that frozen commit, fills validation §6's final-run row, and pins the MANIFEST links to the hash. Brandon makes the last commit and push.
5. Brightspace: attach `README.md`, `MANIFEST.md`, `docs/decision-memo.md`, `docs/validation-and-ai-use.md`, `docs/launch-post.md`; submit.

Optional: delete the old duplicate folder `BrandonOganovich\fin43900-capstone` (identical copy; close the "set GenAI key" terminal tab first).

## Gotchas

- Never paste the GenAI key into chat. PowerShell scripts are blocked (execution policy). git is GitHub Desktop's copy at `C:\Users\brand\AppData\Local\GitHubDesktop\app-3.6.4\resources\app\git\cmd\git.exe`.
- `.gitattributes` keeps `data/` byte-exact; don't remove it.
