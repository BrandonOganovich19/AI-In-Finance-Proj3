# Decision memo: Should the retirement mandate hold Accenture (ACN)?

**AI use:** I used Claude Code to help build and test the system and draft documents, and ChatGPT/Codex to help review the repository and revise the written analysis. Inside the system, Purdue GenAI Studio’s `gemma4:26b-a4b` extracts Accenture’s FY2027 guidance from its earnings release. A guard checks the extracted information before it can affect the valuation.

**Ownership and purpose:** The analysis and final decisions are mine, Brandon Oganovich. This project is for education, not investment advice. The retirement client is fictional.

To: Investment committee, near-retiree mandate | From: Brandon Oganovich | Date: [2026-12-__] | FIN 43900 capstone

## 1. Recommendation

**(a) Action.** I would keep ACN at 0% for now, based on the project’s October 16 price of $229.68. The current model gives it no allocation in any of the three cases. I would reconsider after a price decline or stronger operating results, but only after resolving the model issues below. Any position would stay within the 8% limit.

- Condition(s): This recommendation applies to the fictional near-retiree mandate and its existing limits, including the 10% bad-year loss limit. Before buying, I would refresh the inputs, correct the capex assumption, and resolve the difference between the two equity-return assumptions.
- Reversal trigger(s): I would use the following checkpoints:
  - Price: Through Q2 FY2027, review ACN if it reaches $204.36 or below. The $188.67 low-case entry price provides a more conservative checkpoint. These are review levels, not automatic buy orders.
  - Business performance: At Q1 and Q2 FY2027 results, look for organic growth of at least 4% and Consulting book-to-bill of at least 1.0 in both quarters.
  - Downside: If reported organic growth falls below 2% at either checkpoint, keep the allocation at 0% and revise the valuation.

  Q1 results are scheduled for December 17, 2026. The Q2 checkpoint is expected around March 2027.
- **Committee ask:** Approve a 0% ACN allocation for now, with reconsideration at the stated price and earnings checkpoints after the model revisions are complete.

**(b) The system for decision use: approve / revise / defer / reject.** Revise before approving it for decision use. It connects valuation to portfolio constraints and makes the assumptions visible. However, changing how the equity-return assumptions are reconciled changes the investment decision, and the capex input does not match company guidance. Those issues are material.

- Condition(s) on that verdict: Use the system for scenario analysis while revising it. Approval should require a documented return framework, corrected FY2027 capex, refreshed inputs, a completed Locked Changed-Input Record, and a successful clean run of the final version.
- What would change the verdict: I would move to approval for committee decision support once those revisions are complete and the results can be reproduced. The committee should be able to see which assumptions change the recommendation and why.

## 2. Decision frame

| Item | Value |
|---|---|
| User | Committee for the Project 2 near-retiree mandate (fictional client, about 8 years to retirement, $500,000) |
| Decision | Hold an ACN single-stock sleeve of 0%–8% or not; at what price ACN would earn a weight |
| Horizon | Decision as of October 16, 2026; monitored through Q2 FY2027 results, around March 2027. This is a historical decision framework prepared afterward. The December earnings date is a subsequent monitoring update, not information assumed known on October 16. |
| Constraints | Long-only; stocks ≤ 65%; one fund ≤ 40%; T-bills ≥ 5%; 1-in-20 bad-year loss ≤ 10%; ACN ≤ 8% (Lab 13 issuer limit) |
| As-of | Valuation Aug 31, 2026 (FY2026 10-K); ACN price $229.68 on Oct 16, 2026; risk data through Sep 30, 2026 (flagged mixed-time) |

**From Edition A to Edition B to this system.**
- **Edition A (Sep 3):** WATCH-DEFER on a forward P/E check, with undated triggers.
- **Edition B (Oct 18):** WATCH-DEFER on a five-year FCFF DCF ($197.17 / $214.73 / $227.49), with dated triggers.
- **This system:** feeds that value range into the client's mandate. Edition B focused on what ACN was worth; this system showed me that a stock can look reasonably priced and still fail to earn a place in this client’s portfolio.

## 3. Evidence (system output)

**Corporate → investment handoff:** value per share **$197.17 / $214.73 / $227.49** (low / base / high), against a price of $229.68.

| Case | Value | Value gap per year (5-yr convergence) | ACN expected return | ACN weight chosen | Entry price* |
|---|---:|---:|---:|---:|---:|
| Low | $197.17 | −3.01% | 5.75% | 0% | $188.67 |
| Base | $214.73 | −1.34% | 7.42% | 0% | $204.36 |
| High | $227.49 | −0.19% | 8.57% | 0% | $215.76 |

\*Highest price at which the mandate gives ACN a positive weight, re-valuing ACN at each price.

- **ACN expected return** = the mandate's equity return (10-yr yield 5.26% + 3.5% = 8.76%) + (value / price)^(1/5) − 1. ACN volatility is 35.0% (VTI about 16%), and its correlation with VTI is 0.46.
- **Without ACN, the mandate portfolio** expects 7.31% a year, with a 9.99% bad-year loss (the 10% limit binds).
- **Edition B's INITIATE trigger was "price at or below about $197".** The mandate's entry price is $204.36 in the base case but $188.67 in the low case. I would treat $197 as a review point rather than an automatic buy signal. It is below the base-case entry price of $204.36 but above the low-case entry price of $188.67, so it does not support buying under both scenarios. I would reassess those thresholds after correcting the model.
- **AI extraction** (live, Dec 8): FY2027 guidance of 3%–6% local-currency growth, FX flat, tax 24.5%–26.5%. These match the human-verified drivers exactly. Under prompt v1 the operating margin was missing in both runs and was filled from the verified 16.0%; the revised prompt v2, adopted on Dec 8, extracted it correctly (15.9%–16.1%, GAAP).

## 4. What the system cannot establish

1. **Which equity premium is right.** The DCF requires 10.56% (5.11% + 1.09 × 5.0%); the mandate credits 8.76% (5.26% + 3.5%). Removing the gap either way puts ACN in the portfolio:

   | Reconciliation | Values | ACN weight |
   |---|---|---|
   | Mandate uses the DCF's Ke | unchanged | 0% / 0% / **6%** |
   | DCF uses the mandate's premium | **$243.94 / $266.00 / $282.17** | **6% / 8% / 8%** |

   I would not automatically treat the DCF’s 10.56% required return as an expected return the portfolio will earn. I would provisionally keep the mandate’s 8.76% convention for portfolio comparisons while testing consistent assumptions across both components. The current no-hold result is not robust to this difference: the alternative reconciliations produce positive ACN allocations. That uncertainty supports waiting for a defensible reconciliation rather than choosing whichever assumption produces the preferred answer.
2. **Whether Accenture delivers its guidance**, including Consulting demand under AI substitution.
3. **Capex.** The 8-K guides $900M, while the model uses 0.85% of revenue (about $645M). I would change the FY2027 model input to the $900 million guidance, preserve the original version for comparison, and disclose the revision. I would model later years separately rather than assume $900 million continues indefinitely. The roughly $255 million gap directly affects free cash flow, so disclosure alone is not enough for decision use.
4. **The client's true risk tolerance, and tax or account effects.**

## 5. Triggers the system can measure

My triggers are listed in §1(a). What the system recomputes:
- the ACN price against the entry prices ($188.67 / $204.36 / $215.76);
- new guidance, by re-running the AI extraction on the next 8-K. Q1 FY2027 results: Thursday, December 17, 2026. Accenture’s earnings call is scheduled for 8:00 a.m. Eastern, with the earnings release issued beforehand. Source: Accenture, “Accenture to Announce First-Quarter Fiscal 2027 Results,” December 1, 2026, https://newsroom.accenture.com/news/2026/accenture-to-announce-first-quarter-fiscal-2027-results;
- the equity premium or 10-yr yield (the cross-component check);
- the mandate limits.

Edition B's dated triggers for reference: organic growth ≥ 4% for two quarters with Consulting book-to-bill ≥ 1.0 (Q1 FY27 in Dec 2026, Q2 in Mar 2027); AVOID if organic growth < 2% or a new optimization program on the FY2025 scale.

## 6. Validation and limits (summary)

- **85 tests pass.** The rebuilt DCF reproduces every Edition B number; the sleeve reproduces Project 2's portfolio when ACN is excluded.
- **Cross-component test:** the premium contradiction above; shared-price look-ahead refused.
- **Cold run** from a fresh clone: 7/7 steps passed.
- **Locked Changed-Input Record:** Reducing terminal growth from 3% to 2% lowered ACN values by 9.27%–9.40%, expected returns by 1.87–1.95 percentage points, and entry prices by 8.86%–8.95%, while the allocation remained 0% in every case.
- **Main limits:** terminal value is 71.9% of EV; mixed-time inputs; a 59-month risk window; the model is a reconstruction. Full list: `docs/validation-and-ai-use.md` §4.
