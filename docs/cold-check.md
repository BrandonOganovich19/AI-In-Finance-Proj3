# Cold check before submission

The student checklist's "Cold check before submission", plus the capstone base requirements. ✅ = verified by a run or file check (date given). ☐ = still open. **Who** says whose step it is.

## Cold check

| ✓ | Item | Evidence or how to check | Who |
|---|---|---|---|
| ✅ 2026-12-08 | A clean user can follow the README from a fresh clone and fresh venv; first failure and its resolution recorded | `results/cold_run_log.txt` (7/7 steps passed on `07d02a0`); development failures and their fixes in `docs/validation-and-ai-use.md` §6 | Claude |
| ✅ 2026-12-09 | Repeat the cold run on the final commit | `a2033a2`: 8/8 steps, 85 tests (`results/cold_run_log.txt`). First failure on `0e1eb43` (a test defect), fixed and recorded in validation §6 | Claude |
| ☐ | Optional: a classmate follows the README; record their first failure | §6 | Brandon |
| ☐ | Instructional team can access the repository while logged out | The repo is currently **public** (checked 2026-12-08). If you make it private, add the team as collaborators | Brandon |
| ☐ | Every video is Unlisted or Public and opens while logged out | Open each link in a private browser window. The links go in the Brightspace submission, not GitHub | Brandon |
| ✅ 2026-12-08 | Visible output shows the material inputs, the as-of dates and the decision without running code | `results/integration_output.txt` | Claude |
| ✅ / ☐ | Captions and transcripts have correct finance terms, tickers, names and material numbers | Repo transcripts come from the scripts, so the terms and numbers match (checked). YouTube auto-captions: Brandon to glance at ACN, FCFF, WACC and the dollar figures | Brandon |
| ✅ 2026-12-09 | Memo, visible output, transcripts and validation record don't conflict | Every dollar figure in the README, MANIFEST, memo, validation doc, launch post and 3 transcripts matches a results file; the test count corrected to 85 everywhere | Claude |
| ✅ 2026-12-08 | No password, key, token, credential, private data or `.env` committed | `scripts/scan_secrets.py`: clean on the working tree and git history (1 commit) | Claude |
| ✅ 2026-12-09 | Repeat the secrets scan on the final commit | Clean: working tree and all 9 commits | Claude |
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
