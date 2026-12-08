# From Valuation to Portfolio Decision: Does Accenture Belong in a Retirement Mandate?

**AI use:** I used Claude Code to help build and test the system and draft documents, and ChatGPT/Codex to help review the repository and revise the written analysis. Inside the system, Purdue GenAI Studio’s `gemma4:26b-a4b` extracts Accenture’s FY2027 guidance from its earnings release. A guard checks the extracted information before it can affect the valuation.

**Ownership and purpose:** The analysis and final decisions are mine, Brandon Oganovich. This project is for education, not investment advice. The retirement client is fictional.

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

The AI got four of five guidance items right twice, word for word. Both times it left the operating margin blank, although it's printed in the release. The guard caught it, and the system fell back to my verified number. A revised prompt that asks for the full-year GAAP margin explicitly then extracted it correctly, and it is now the default. The AI left out operating-margin guidance even though it was in the filing, which showed me that a plausible response can still be incomplete. The fallback kept the model running, but the omission reinforced why AI-generated inputs need to be checked against the original source.

The finding I didn't expect came from a test that checks the two halves against each other. My valuation assumes investors require 10.56% a year from Accenture's stock. My portfolio app assumes stocks return 8.76%. Each half was internally reasonable; together they contradict each other. When I made them agree, either way, Accenture entered the portfolio. The "hold none" answer rested on an assumption I had never compared across my two projects.

## What I decided

My recommendation is to keep ACN at a 0% allocation based on the project’s October 16, 2026 price of $229.68. The current model assigns no position in any valuation case, but that result depends on assumptions that still need work. The difference between the DCF’s required return and the mandate’s expected return can change the allocation, and the model’s FY2027 capex assumption is below company guidance.

I would ask the committee to maintain the 0% position while those issues are resolved. The current base-case entry price of $204.36 would prompt a review, with $188.67 providing a more conservative checkpoint. Neither would trigger an automatic purchase. I would also reassess operating performance at Q1 and Q2 FY2027 results.
My verdict on the system is to revise it before approving it for decision use. It is useful for comparing scenarios, but its assumptions need to be consistent and defensible before they support an investment.

## What I learned about building with AI

Building this system taught me that AI can speed up implementation without removing the need for judgment. It helped connect the valuation and portfolio models, write tests, and identify an inconsistency between their return assumptions. Those contributions made the project more useful, but they also gave me more things to verify.

## Try it

The code, data, tests and every AI record are at github.com/BrandonOganovich19/AI-In-Finance-Proj3. [Brandon: link to the committee video.]
