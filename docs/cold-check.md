# Cold check before submission

The student checklist's "Cold check before submission", plus the capstone base requirements. ✅ = verified by a run or file check (date given). ☐ = still open. **Who** says whose step it is.

## Cold check

| ✓ | Item | Evidence or how to check | Who |
|---|---|---|---|
| ✅ 2026-12-08 | A clean user can follow the README from a fresh clone and fresh venv; first failure and its resolution recorded | `results/cold_run_log.txt` (7/7 steps passed on `07d02a0`); development failures and their fixes in `docs/validation-and-ai-use.md` §6 | Claude |
| ☐ | Repeat the cold run on the **frozen** commit | `.\.venv\Scripts\python.exe scripts\cold_run.py` | Claude, after your final push |
| ☐ | Optional: a classmate follows the README; record their first failure | §6 | Brandon |
| ☐ | Instructional team can access the repository while logged out | The repo is currently **public** (checked 2026-12-08). If you make it private, add the team as collaborators | Brandon |
| ☐ | Every video is Unlisted or Public and opens while logged out | Open each link in a private browser window. The links go in the Brightspace submission, not GitHub | Brandon |
| ✅ 2026-12-08 | Visible output shows the material inputs, the as-of dates and the decision without running code | `results/integration_output.txt` | Claude |
| ☐ | Captions and transcripts have correct finance terms, tickers, names and material numbers | Check: ACN, Accenture, FCFF, WACC, Ke, $197.17 / $214.73 / $227.49, $229.68, $188.67 / $204.36 / $215.76, 10.56% / 8.76%, gemma4 | Brandon |
| ☐ | Memo, visible output, transcripts and validation record don't conflict | Claude can run a number-by-number check once the memo and transcripts are written | Claude + Brandon |
| ✅ 2026-12-08 | No password, key, token, credential, private data or `.env` committed | `scripts/scan_secrets.py`: clean on the working tree and git history (1 commit) | Claude |
| ☐ | Repeat the secrets scan on the frozen commit | Same script | Claude |
| ☐ | Every recommendation has a condition, a reversal trigger and a committee ask | `docs/decision-memo.md` §1 | Brandon |

## Base requirements

| ✓ | # | Requirement | Status |
|---|---|---|---|
| ✅ | 1 | Runs from the README for a stranger | Cold run 7/7 |
| ✅ | 2 | Integration with one material input; reuse disclosed | Value range → mandate; `REUSED.md` |
| ✅ / ☐ | 3 | Load-bearing AI with a guard and one documented challenge case | Built; live and manual runs recorded. ☐ **Challenge case: Brandon** |
| ✅ / ☐ | 4 | Locked Changed-Input Record | Prediction commit `56e4a0f` (16:45:20 EST) → locked run 21:45:56 UTC; facts in Part 2. ☐ **Part 2 judgment lines: Brandon** |
| ✅ | 5 | Cross-component test | `tests/test_cross_component.py` |
| ☐ | 6 | Two-part recommendation, limits, reversal triggers | ☐ **Memo conclusions: Brandon** |
| ☐ | 7 | Two statements open the README, memo, each video and the launch post | Drafted in every doc (confirm); ☐ **say them at the start of each video** |

## Deliverables

| ✓ | Item |
|---|---|
| ✅ | GitHub repository with the AI component named by file and function (`MANIFEST.md`) |
| ☐ | `docs/decision-memo.md` (scaffolded; conclusions are Brandon's) |
| ☐ | `docs/validation-and-ai-use.md` (filled except dispositions, the challenge case and LCIR Part 1/2) |
| ☐ | Three YouTube videos and transcripts (`docs/transcript-video-1/2/3.txt`) |
| ☐ | `docs/launch-post.md` (draft scaffold) |
| ☐ | `MANIFEST.md` with video links, durations, timestamps, access confirmation and the frozen hash |
| ☐ | Same `.md` files attached to Brightspace |
