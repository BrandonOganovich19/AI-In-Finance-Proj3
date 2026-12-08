# Video 3 script: Committee presentation

Target length about 7 minutes; YouTube limit 8:00. About 929 spoken words, which is roughly 6.2–6.9 minutes at a natural pace. Slides (kept on this computer only, not in the repository): `docs/videos/video-3-slides.pptx` (the same text is in each slide's speaker notes).

This is a draft to read in your own voice; change any wording you like. The decision lines in Video 3 are your memo words. Face on camera, captions on, YouTube Unlisted or Public.

**Recording order:** start the recording with the app already running (`.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py`, opened once beforehand so it loads fast). Say the two statements over the live app, do the demo, then switch to the slides from slide 2. Slide 1 is only your cue card. Keep the GenAI key out of view.

## 0:00  Slide 1: [LIVE APP: start recording here]

Hi, I'm Brandon Oganovich, and this is the system running live. Before I start, two statements. I used Claude Code to help build and test the system and draft documents, and ChatGPT and Codex to help review the repository and revise the written analysis. Inside the system, Purdue GenAI Studio's gemma4 model extracts Accenture's fiscal 2027 guidance from its earnings release, and a guard checks the extracted information before it can affect the valuation. The analysis and final decisions are mine. This project is for education, not investment advice, and the retirement client is fictional. I start it with one command, and the page loads. Section zero shows where this run's drivers came from. Section one is the valuation: 197.17, 214.73 and 227.49 dollars per share, against a price of 229.68. That range is handed to the mandate. In section two, ACN's weight is zero in all three cases, and the entry prices are 188.67, 204.36 and 215.76. Now I'll type 195 into the what-if price. Both components re-run: the base case now holds 6 percent ACN, the high case 8, and the low case still none. Back to 229.68. Section three flags the contradiction I'll come back to. Now, the recommendation.

## 2:12  Slide 2: Recommendation to the committee

My question for the committee is whether this retirement mandate should hold Accenture.

## 2:20  Slide 3: Decision frame

The client is the fictional near-retiree from Project 2: about eight years from retirement, with 500 thousand dollars and a written mandate. Stocks are capped at 65 percent, any single fund at 40, the T-bill reserve is at least 5 percent, the estimated bad-year loss is at most 10 percent, and Accenture as a single issuer is at most 8 percent. The decision is whether to hold an Accenture sleeve, and at what price that would change. It is made as of October 16, 2026, and monitored through second-quarter results around March 2027.

## 3:03  Slide 4: From Edition A to this system

In September, Edition A called Accenture watch-defer on a forward P/E check, with undated triggers. In October, Edition B kept watch-defer on a five-year cash flow model valuing it at 197 to 227 dollars, with dated triggers. This system asks a different question: not what Accenture is worth, but whether it belongs in this client's portfolio, at what size and price. Edition B focused on what ACN was worth; this system showed me that a stock can look reasonably priced and still fail to earn a place in this client's portfolio.

## 3:45  Slide 5: Recommendation

I would keep ACN at 0 percent for now, based on the project's October 16 price of 229.68. The current model gives it no allocation in any of the three cases. I would reconsider after a price decline or stronger operating results, but only after resolving the model issues I'll describe. Any position would stay within the 8 percent limit. Before buying, I would refresh the inputs, correct the capex assumption, and resolve the difference between the two equity-return assumptions.

## 4:22  Slide 6: Evidence

Here is the evidence. Accenture's price is above all three valuation cases, so the value gap is negative and its expected return falls below the other stock funds. With 35 percent volatility, the mandate gives it no weight. The entry prices tell us when that changes. My Edition B trigger was about 197 dollars. I would treat 197 as a review point rather than an automatic buy signal. It is below the base-case entry price of 204.36 but above the low-case entry price of 188.67, so it does not support buying under both scenarios.

## 5:06  Slide 7: What the system cannot establish

What the system cannot establish is which equity return is right. The DCF requires 10.56 percent; the mandate credits 8.76. Removing that gap either way puts ACN in the portfolio. I would not automatically treat the DCF's 10.56 percent required return as an expected return the portfolio will earn. I would provisionally keep the mandate's 8.76 percent convention while testing consistent assumptions across both components. The current no-hold result is not robust to this difference, and that uncertainty supports waiting for a defensible reconciliation rather than choosing whichever assumption produces the preferred answer.

## 5:48  Slide 8: Reversal triggers

These are my checkpoints. On price: through the second quarter of fiscal 2027, review ACN if it reaches 204.36 or below, with 188.67 as a more conservative checkpoint. These are review levels, not automatic buy orders. On the business: at first- and second-quarter results, look for organic growth of at least 4 percent and Consulting book-to-bill of at least 1.0 in both quarters. On the downside: if organic growth falls below 2 percent, keep the allocation at zero and revise the valuation. First-quarter results are scheduled for December 17.

## 6:30  Slide 9: How far to trust it

How far can the committee trust these numbers? The rebuilt valuation reproduces every Edition B figure, 85 automated tests pass, and a clean install from GitHub runs end to end. My locked test, cutting terminal growth from 3 to 2 percent, moved every output in the direction I predicted beforehand and left the decision unchanged. The open issues are the two I have named: the equity-return contradiction and capex.

## 7:02  Slide 10: Verdict on the system

My verdict on the system is to revise it before approving it for decision use. It connects valuation to portfolio constraints and makes the assumptions visible. However, changing how the equity-return assumptions are reconciled changes the investment decision, and the capex input does not match company guidance. Until then, use it for scenario analysis. Approval should require a documented return framework, corrected fiscal 2027 capex, refreshed inputs, and a clean run of the final version.

## 7:37  Slide 11: The ask

So my ask is this: approve a 0 percent ACN allocation for now, with reconsideration at the stated price and earnings checkpoints after the model revisions are complete. Thank you.

