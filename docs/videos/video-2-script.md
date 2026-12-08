# Video 2 script: Technical overview

Target length about 5 minutes; YouTube limit 10:00. About 727 spoken words, which is roughly 4.8–5.4 minutes at a natural pace. Slides (kept on this computer only, not in the repository): `docs/videos/video-2-slides.pptx` (the same text is in each slide's speaker notes).

This is a draft to read in your own voice; change any wording you like. The decision lines in Video 3 are your memo words. Face on camera, captions on, YouTube Unlisted or Public.

## 0:00  Slide 1: Technical overview

Hi, I'm Brandon Oganovich. Before I start, two statements. I used Claude Code to help build and test the system and draft documents, and ChatGPT and Codex to help review the repository and revise the written analysis. Inside the system, Purdue GenAI Studio's gemma4 model extracts Accenture's fiscal 2027 guidance from its earnings release, and a guard checks the extracted information before it can affect the valuation. The analysis and final decisions are mine. This project is for education, not investment advice, and the retirement client is fictional. This video is the technical overview: the architecture, the data, the two components, the AI guard, and how the whole thing is tested.

## 0:51  Slide 2: Architecture

One material input crosses from the corporate side to the investment side. On the left, the corporate component rolls my Lab 10 engine forward to the fiscal 2026 10-K and returns a low, base and high value per share. That range, with its valuation date and price, is handed to the investment component: my Project 2 mandate engine, with Accenture added as one more holding, capped at 8 percent. Both reused engines are byte-identical to the originals, and tests check their hashes. Above them, the AI component feeds the fiscal 2027 drivers.

## 1:33  Slide 3: Data and as-of boundary

Every input has a source and a date. The balance sheet comes from the 10-K on SEC EDGAR, with the raw pages saved. Guidance comes from the October 1 earnings release. Prices come from Yahoo and the ten-year yield from ALFRED. The dates are deliberately mixed: the valuation is as of August 31, risk data runs through September 30, and the price is October 16, the first close after the 10-K was public. The app flags this on screen, and a price dated before the filing is refused as look-ahead.

## 2:15  Slide 4: From value to portfolio weight

Here's how a value per share becomes a portfolio weight. Accenture's expected return is the mandate's equity return of 8.76 percent, plus the gap between value and price closed over five years. With 35 percent volatility, the optimizer tests every mix of the six funds plus ACN against the limits: stocks at most 65 percent, a T-bill reserve, and a 10 percent bad-year loss limit, which binds. At 229.68 dollars, ACN gets zero in all three cases. It would start earning a weight at 204.36 in the base case and 188.67 in the low case.

## 2:58  Slide 5: The AI component and its guard

The AI component is extract_guidance in app/ai/guidance.py. Gemma reads the release and returns five fields as JSON, each with a quote. The guard checks every field on its own: the right types, plausible bounds, low below high, a GAAP basis, the quote found word for word in the filing, every number inside its quote, and the quote under a full-year heading, not a quarterly one. A failed field falls back to my verified value, and the run is labeled as mixed. Prompt version one missed the margin twice. Version two passed all five fields and is now the default.

## 3:44  Slide 6: Cross-component test

The cross-component test found the most important issue in the system. The DCF prices Accenture's equity at a 10.56 percent required return. The mandate credits every stock with 8.76. Each assumption was reasonable on its own, but together they contradict each other by 1.8 points. When I remove the gap either way, Accenture enters the portfolio: 6 percent in the high case if the mandate uses the DCF's rate, and 6 to 8 percent in every case if the DCF uses the mandate's. The system reports this; it doesn't choose. A second check refuses any shared price dated before the 10-K.

## 4:30  Slide 7: Validation

Validation has three parts. There are 85 tests, including known answers: the rebuilt model reproduces every Edition B number, and without ACN the sleeve reproduces Project 2's portfolio exactly. For the locked changed-input record, I committed my AI-off prediction, then ran it 36 seconds later: cutting terminal growth from 3 to 2 percent lowered values about 9.3 percent and entry prices about 8.9 percent, and the weight stayed at zero. Every direction matched my prediction. And a cold run from a fresh clone passed all seven steps.

## 5:10  Slide 8: Limits that drive action

Three limits matter most. The equity-premium contradiction can flip the answer. Capex guidance of 900 million dollars is above the model's assumption, so it's a required revision. And terminal value is about 72 percent of enterprise value. That's why the next video recommends revising the system before approving it. Thanks for watching.

