# [Brandon: title, e.g. "What happened when I wired my stock valuation into a retirement portfolio"]

**AI use:** I built this with Claude (Anthropic; Claude Code, model Claude Opus 5.5) as a coding assistant. Inside the system, Purdue GenAI Studio's `gemma4:26b-a4b` reads Accenture's earnings release, and a guard checks every number it extracts. [Brandon: confirm or edit.]

**Ownership and purpose:** The analysis and the decision are mine. This is education, not investment advice. [Brandon: confirm or edit.]

> DRAFT SCAFFOLD, about 800 words. Not graded; publishing is optional. The factual paragraphs below are drafts drawn from the build log for you to rewrite in your own voice. Your conclusions go in the `[Brandon: …]` slots. Current draft body: about 500 words; your two slots add about 270.

## The question

In October I valued Accenture with a five-year discounted cash flow model and got $197 to $227 a share, against a market price of $229.68. My call was "watch, don't buy yet." But a valuation answers *what a company is worth*. It doesn't answer the question a real committee asks: *does this stock belong in this client's portfolio, and how much of it?* For my FIN 43900 capstone I joined the two halves of my semester's work, the Accenture valuation and a retirement-portfolio mandate app, into one system.

## What I built

The corporate side is my Edition B valuation, rebuilt. The original model file was never saved, so I reconstructed it from the memo and the company's 10-K, and checked it against every number the memo printed. All of them matched to the cent, and the repair is disclosed.

The investment side is my Project 2 mandate engine for a fictional near-retiree. It works under the limits a real committee would write: at most 65% in stocks, a cap on the estimated bad-year loss, and a T-bill reserve. I added Accenture as one more holding, capped at 8% under a single-issuer rule.

The handoff between the two sides is one number: the value range. The gap between value and price becomes Accenture's expected return inside the portfolio.

The AI piece reads Accenture's earnings release and pulls out next year's guidance. It's harder than it sounds. The release states the outlook three times, and the first-quarter range sits right above the full-year range under the same label, so a simple text search grabs the wrong number. A guard checks that every number the AI returns appears word for word in the filing, under a full-year heading.

## What the system found

At $229.68, the portfolio holds **zero** Accenture in all three valuation cases. Accenture would start to earn a place at about $204 in the base case, but only at $189 in the pessimistic case, which is lower than the $197 trigger I had written in October.

The AI got four of five guidance items right twice, word for word. Both times it left the operating margin blank, although it's printed in the release. The guard caught it, and the system fell back to my verified number. [Brandon: what you made of that.]

The finding I didn't expect came from a test that checks the two halves against each other. My valuation assumes investors require 10.56% a year from Accenture's stock. My portfolio app assumes stocks return 8.76%. Each half was internally reasonable; together they contradict each other. When I made them agree, either way, Accenture entered the portfolio. The "hold none" answer rested on an assumption I had never compared across my two projects.

## What I decided

[Brandon: your recommendation, its conditions, the trigger that would reverse it, and your verdict on whether this system is fit for decision use. About 150 words.]

## What I learned about building with AI

[Brandon: about 120 words. Candidates from your build log: the return formula you switched away from; the missing model file; the expired API key and the manual protocol; tests that caught real failures (time zones, line endings).]

## Try it

The code, data, tests and every AI record are at github.com/BrandonOganovich19/AI-In-Finance-Proj3. [Brandon: link to the committee video.]
