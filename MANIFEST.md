# Submission manifest: FIN 43900 capstone, Integrated Financial Analysis System

**AI use:** I used Claude Code to help build and test the system and draft documents, and ChatGPT/Codex to help review the repository and revise the written analysis. Inside the system, Purdue GenAI Studio’s `gemma4:26b-a4b` extracts Accenture’s FY2027 guidance from its earnings release. A guard checks the extracted information before it can affect the valuation.
**Ownership and purpose:** The analysis and final decisions are mine, Brandon Oganovich. This project is for education, not investment advice. The retirement client is fictional.

Repository: **https://github.com/BrandonOganovich19/AI-In-Finance-Proj3**
Frozen commit: **[`cf449eb`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/tree/cf449eb45009598f18df7cdbbdb81d2fb324d25e)** (cf449eb45009598f18df7cdbbdb81d2fb324d25e), 2026-12-09. Every link below is pinned to it. The final cold run (8/8 steps, 85 tests) ran on `a2033a2`; `cf449eb` changed documentation only.

## Required items

| Item | Location (GitHub) |
|---|---|
| Repository | https://github.com/BrandonOganovich19/AI-In-Finance-Proj3 |
| README (start here) | https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/cf449eb45009598f18df7cdbbdb81d2fb324d25e/README.md |
| **AI component: file and function** | [`app/ai/guidance.py`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/cf449eb45009598f18df7cdbbdb81d2fb324d25e/app/ai/guidance.py), `extract_guidance()`; guard `guard()`; client [`app/ai/genai_client.py`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/cf449eb45009598f18df7cdbbdb81d2fb324d25e/app/ai/genai_client.py), `chat()` |
| Corporate component | [`app/corporate/acn_fcff.py`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/cf449eb45009598f18df7cdbbdb81d2fb324d25e/app/corporate/acn_fcff.py), `valuation_range()` |
| Investment component | [`app/investment/acn_sleeve.py`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/cf449eb45009598f18df7cdbbdb81d2fb324d25e/app/investment/acn_sleeve.py), `evaluate()` |
| Handoff (material input) | [`app/integration.py`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/cf449eb45009598f18df7cdbbdb81d2fb324d25e/app/integration.py), `run()` |
| Cross-component test | [`tests/test_cross_component.py`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/cf449eb45009598f18df7cdbbdb81d2fb324d25e/tests/test_cross_component.py); [`app/checks.py`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/cf449eb45009598f18df7cdbbdb81d2fb324d25e/app/checks.py) |
| Decision memo | [`docs/decision-memo.md`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/cf449eb45009598f18df7cdbbdb81d2fb324d25e/docs/decision-memo.md) |
| Validation and AI use, with the Locked Changed-Input Record (§5) | [`docs/validation-and-ai-use.md`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/cf449eb45009598f18df7cdbbdb81d2fb324d25e/docs/validation-and-ai-use.md) |
| Locked record: prediction commit | [`56e4a0f`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/commit/56e4a0f7d5dd137ecf57e5057d70756fd31a9e33), 2026-12-08 16:45:20 EST, before the run at 21:45:56 UTC |
| Locked record: run output | [`results/changed_input/`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/tree/cf449eb45009598f18df7cdbbdb81d2fb324d25e/results/changed_input) |
| Launch post draft | [`docs/launch-post.md`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/cf449eb45009598f18df7cdbbdb81d2fb324d25e/docs/launch-post.md) |
| Visible executed output | [`results/integration_output.txt`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/cf449eb45009598f18df7cdbbdb81d2fb324d25e/results/integration_output.txt); [`results/acn_fcff_output.txt`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/cf449eb45009598f18df7cdbbdb81d2fb324d25e/results/acn_fcff_output.txt) |
| AI records (prompt, reply, guard) | [`results/ai/`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/tree/cf449eb45009598f18df7cdbbdb81d2fb324d25e/results/ai) |
| Cold run log | [`results/cold_run_log.txt`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/cf449eb45009598f18df7cdbbdb81d2fb324d25e/results/cold_run_log.txt) |
| Data card and lineage | [`data/SOURCES.md`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/cf449eb45009598f18df7cdbbdb81d2fb324d25e/data/SOURCES.md) |
| Reused work disclosure | [`REUSED.md`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/cf449eb45009598f18df7cdbbdb81d2fb324d25e/REUSED.md) |
| Build log | [`docs/build-log.md`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/cf449eb45009598f18df7cdbbdb81d2fb324d25e/docs/build-log.md) |
| Dependencies | [`requirements.txt`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/cf449eb45009598f18df7cdbbdb81d2fb324d25e/requirements.txt) (Python 3.13); [`.env.example`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/cf449eb45009598f18df7cdbbdb81d2fb324d25e/.env.example) (placeholder only) |
| Deployment (optional) | None; runs locally from the README |

## Videos (YouTube, Unlisted or Public, captions on)

The YouTube links are submitted in the Brightspace assignment, not in this repository.

| Video | Title | Link | Duration (limit) | Transcript |
|---|---|---|---|---|
| 1. How I built it with AI | Project 3 Video 1 | Brightspace submission | 4:10 (≤ 6:00) | [`docs/transcript-video-1.txt`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/cf449eb45009598f18df7cdbbdb81d2fb324d25e/docs/transcript-video-1.txt) |
| 2. Technical overview | Project 3 Video 2 | Brightspace submission | 5:09 (≤ 10:00) | [`docs/transcript-video-2.txt`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/cf449eb45009598f18df7cdbbdb81d2fb324d25e/docs/transcript-video-2.txt) |
| 3. Committee presentation (opens with the live system) | Project 3 Video 3 | Brightspace submission | 7:07 (≤ 8:00) | [`docs/transcript-video-3.txt`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/cf449eb45009598f18df7cdbbdb81d2fb324d25e/docs/transcript-video-3.txt) |


## Access confirmation
- [x] Repository opens while logged out (it is public). Checked by Brandon, 2026-12-09
- [x] Each video opens while logged out, and its captions are on. Checked by Brandon, 2026-12-09

## Frozen-file checklist
- [x] Final commit pushed; hash entered above; links pinned to it
- [x] `scripts/cold_run.py` passed: 8/8 on `a2033a2`, code identical to the frozen commit (`results/cold_run_log.txt`)
- [x] `scripts/scan_secrets.py`: no secrets in the working tree or git history (9 commits)
- [x] Memo, visible output, transcripts and validation record agree (`docs/cold-check.md`)
- [ ] Same `.md` files attached to Brightspace: `docs/decision-memo.md`, `docs/validation-and-ai-use.md`, `docs/launch-post.md`, `MANIFEST.md`, `README.md`
