# Submission manifest: FIN 43900 capstone, Integrated Financial Analysis System

**AI use:** I used Claude Code to help build and test the system and draft documents, and ChatGPT/Codex to help review the repository and revise the written analysis. Inside the system, Purdue GenAI Studio’s `gemma4:26b-a4b` extracts Accenture’s FY2027 guidance from its earnings release. A guard checks the extracted information before it can affect the valuation.
**Ownership and purpose:** The analysis and final decisions are mine, Brandon Oganovich. This project is for education, not investment advice. The retirement client is fictional.

Repository: **https://github.com/BrandonOganovich19/AI-In-Finance-Proj3**
Frozen commit: **[hash, after the final commit]**. Pin every link below to it before you submit by replacing `blob/main` with `blob/<hash>`. [Brandon]

## Required items

| Item | Location (GitHub) |
|---|---|
| Repository | https://github.com/BrandonOganovich19/AI-In-Finance-Proj3 |
| README (start here) | https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/main/README.md |
| **AI component: file and function** | [`app/ai/guidance.py`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/main/app/ai/guidance.py), `extract_guidance()`; guard `guard()`; client [`app/ai/genai_client.py`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/main/app/ai/genai_client.py), `chat()` |
| Corporate component | [`app/corporate/acn_fcff.py`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/main/app/corporate/acn_fcff.py), `valuation_range()` |
| Investment component | [`app/investment/acn_sleeve.py`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/main/app/investment/acn_sleeve.py), `evaluate()` |
| Handoff (material input) | [`app/integration.py`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/main/app/integration.py), `run()` |
| Cross-component test | [`tests/test_cross_component.py`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/main/tests/test_cross_component.py); [`app/checks.py`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/main/app/checks.py) |
| Decision memo | [`docs/decision-memo.md`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/main/docs/decision-memo.md) |
| Validation and AI use, with the Locked Changed-Input Record (§5) | [`docs/validation-and-ai-use.md`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/main/docs/validation-and-ai-use.md) |
| Locked record: prediction commit | [`56e4a0f`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/commit/56e4a0f7d5dd137ecf57e5057d70756fd31a9e33), 2026-12-08 16:45:20 EST, before the run at 21:45:56 UTC |
| Locked record: run output | [`results/changed_input/`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/tree/main/results/changed_input) |
| Launch post draft | [`docs/launch-post.md`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/main/docs/launch-post.md) |
| Visible executed output | [`results/integration_output.txt`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/main/results/integration_output.txt); [`results/acn_fcff_output.txt`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/main/results/acn_fcff_output.txt) |
| AI records (prompt, reply, guard) | [`results/ai/`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/tree/main/results/ai) |
| Cold run log | [`results/cold_run_log.txt`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/main/results/cold_run_log.txt) |
| Data card and lineage | [`data/SOURCES.md`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/main/data/SOURCES.md) |
| Reused work disclosure | [`REUSED.md`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/main/REUSED.md) |
| Build log | [`docs/build-log.md`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/main/docs/build-log.md) |
| Dependencies | [`requirements.txt`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/main/requirements.txt) (Python 3.13); [`.env.example`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/main/.env.example) (placeholder only) |
| Deployment (optional) | None; runs locally from the README |

## Videos (YouTube, Unlisted or Public, captions on)

| Video | Title | Link | Duration (limit) | Transcript |
|---|---|---|---|---|
| 1. How I built it with AI | [Brandon] | [YouTube link] | [m:ss] (≤ 6:00) | [`docs/transcript-video-1.txt`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/main/docs/transcript-video-1.txt) |
| 2. Technical overview | [Brandon] | [YouTube link] | [m:ss] (≤ 10:00) | [`docs/transcript-video-2.txt`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/main/docs/transcript-video-2.txt) |
| 3. Committee presentation (opens with the live system) | [Brandon] | [YouTube link] | [m:ss] (≤ 8:00) | [`docs/transcript-video-3.txt`](https://github.com/BrandonOganovich19/AI-In-Finance-Proj3/blob/main/docs/transcript-video-3.txt) |

### Timestamp indices
[Brandon: after recording, list each video's sections with start times. The outline in `docs/video-outlines.md` has the planned sections.]

- Video 1: 0:00 Two statements · [ ] · [ ]
- Video 2: 0:00 Two statements · [ ] · [ ]
- Video 3: 0:00 Two statements · 0:__ Live system · [ ] · [ ]

## Access confirmation
- [ ] Repository opens while logged out (it is public), or the instructional team is added as collaborators (if private). [Brandon: date checked]
- [ ] Each video opens while logged out, and its captions are on. [Brandon: date checked]

## Frozen-file checklist
- [ ] Final commit pushed; hash entered above; links pinned to it
- [ ] `scripts/cold_run.py` passed on the frozen commit (`results/cold_run_log.txt`)
- [ ] `scripts/scan_secrets.py`: no secrets in the working tree or git history
- [ ] Memo, visible output, transcripts and validation record agree (`docs/cold-check.md`)
- [ ] Same `.md` files attached to Brightspace: `docs/decision-memo.md`, `docs/validation-and-ai-use.md`, `docs/launch-post.md`, `MANIFEST.md`, `README.md`
