# Video 1 script: How I built it with AI

Target length about 5 minutes; YouTube limit 6:00. About 665 spoken words, which is roughly 4.4–4.9 minutes at a natural pace. Slides (kept on this computer only, not in the repository): `docs/videos/video-1-slides.pptx` (the same text is in each slide's speaker notes).

This is a draft to read in your own voice; change any wording you like. The decision lines in Video 3 are your memo words. Face on camera, captions on, YouTube Unlisted or Public.

## 0:00  Slide 1: How I built it with AI

Hi, I'm Brandon Oganovich. Before I start, two statements. I used Claude Code to help build and test the system and draft documents, and ChatGPT and Codex to help review the repository and revise the written analysis. Inside the system, Purdue GenAI Studio's gemma4 model extracts Accenture's fiscal 2027 guidance from its earnings release, and a guard checks the extracted information before it can affect the valuation. The analysis and final decisions are mine. This project is for education, not investment advice, and the retirement client is fictional. In this video I'll walk through how I built the system with AI: what worked, what broke, and where I had to step in.

## 0:51  Slide 2: The task

The capstone asked me to join my corporate-finance work and my investment work into one system. Project 1 was my Accenture valuation, a five-year discounted cash flow model that valued ACN at about 197 to 227 dollars a share. Project 2 was a retirement-portfolio app that checks a near-retiree's portfolio against a written mandate. I set ground rules for the AI from the start: small steps, no commits on my behalf, and no writing my prediction or my conclusions. Those stayed mine.

## 1:29  Slide 3: The missing model

The first thing the AI did was audit my folders, and it found a real problem. The Edition B model file behind my 197-to-227 range had never been saved, not on my computer and not on GitHub. The numbers existed only in my memo. I decided to rebuild it and disclose it as a repair. It was rebuilt on my unchanged Lab 10 engine and the fiscal 2026 10-K, and every number the memo printed came back to the cent: the three cases, the bridge to equity value, all nine cells of the sensitivity grid, and the reverse DCF. Four conventions were inferred from Lab 10, and those are disclosed.

## 2:19  Slide 4: Where I corrected the AI

To connect the two halves, the value gap had to become an expected return. The first formula the AI offered, the value gap plus the dividend yield, sounded reasonable. But it gave Accenture only about 3 percent a year even at fair value, while every stock fund in the mandate earned 8.76 percent. ACN could never enter at any realistic price, so the convention would decide the answer before the valuation did. I rejected it and chose a formula that gives ACN the same equity return as the other stocks, plus the annualized value gap.

## 3:03  Slide 5: The AI component, and when it failed

Inside the system, gemma reads Accenture's earnings release and pulls out next year's guidance. Plain code struggles here, because the first-quarter range sits right above the full-year range under the same label. Building it did not go smoothly. My first API key had expired, so I used the documented manual protocol. Then gemma left the operating margin blank, twice, and the guard caught it both times. I chose a field-level fallback, checked the filing myself, and found the margin printed right there: 15.9 to 16.1 percent. I specified a second version of the prompt. It extracted all five fields, and I adopted it.

## 3:50  Slide 6: Failures the tests caught

Tests caught real failures before anyone else could. A fresh environment was missing time-zone data. Git on Windows would have rewritten line endings in my data files and broken the hash checks. The first entry-price calculation ignored that the discount rate itself depends on the price, which put the entry prices up to 2 dollars too low. Each of these would have shown up as a broken install or a wrong number for whoever ran the system next, so finding them early was one of the most useful things the testing did.

## 4:33  Slide 7: What I learned

Building this system taught me that AI can speed up implementation without removing the need for judgment. It helped connect the valuation and portfolio models, write tests, and identify an inconsistency between their return assumptions. Those contributions made the project more useful, but they also gave me more things to verify. The next video covers how the system works, and the third presents my recommendation to the committee. Thanks for watching.

