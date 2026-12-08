# Decision memo: Should the retirement mandate hold Accenture (ACN)?

**AI use:** I used Claude (Anthropic; Claude Code, model Claude Opus 5.5) to build and test the system and to draft this memo's structure and evidence tables. Inside the system, Purdue GenAI Studio's `gemma4:26b-a4b` extracts Accenture's FY2027 guidance from its earnings release, checked by a guard. [Brandon: confirm or edit.]

**Ownership and purpose:** The analysis and the decision are mine (Brandon Oganovich). This is education, not investment advice. The client is fictional. [Brandon: confirm or edit.]

To: Investment committee, near-retiree mandate | From: Brandon Oganovich | Date: [2026-12-__] | FIN 43900 capstone

> **How to use this scaffold.** Every number below comes from the system (`results/integration_output.txt`, `results/acn_fcff_output.txt`). Text in `[Brandon: …]` is yours to write: the action, its conditions, the triggers, the committee ask and the verdict on the system. Target length: about two pages. Delete these notes when done.

## 1. Recommendation

**(a) Action.** [Brandon: e.g. hold / do not hold an ACN sleeve now; the size range if held; the price or evidence that would change it.]

- Condition(s): [Brandon]
- Reversal trigger(s): [Brandon, measurable and dated; see §5 for what the system can measure]
- **Committee ask:** [Brandon: the one decision you want the committee to make now]

**(b) The system for decision use: approve / revise / defer / reject.** [Brandon: your verdict and why. Weigh §4, what the system can't establish, especially the equity-premium contradiction.]

- Condition(s) on that verdict: [Brandon]
- What would change the verdict: [Brandon]

## 2. Decision frame

| Item | Value |
|---|---|
| User | Committee for the Project 2 near-retiree mandate (fictional client, about 8 years to retirement, $500,000) |
| Decision | Hold an ACN single-stock sleeve of 0%–8% or not; at what price ACN would earn a weight |
| Horizon | Decision as of Oct 16, 2026; monitored through Q2 FY2027 results (about March 2027) [Brandon: confirm] |
| Constraints | Long-only; stocks ≤ 65%; one fund ≤ 40%; T-bills ≥ 5%; 1-in-20 bad-year loss ≤ 10%; ACN ≤ 8% (Lab 13 issuer limit) |
| As-of | Valuation Aug 31, 2026 (FY2026 10-K); ACN price $229.68 on Oct 16, 2026; risk data through Sep 30, 2026 (flagged mixed-time) |

**From Edition A to Edition B to this system.**
- **Edition A (Sep 3):** WATCH-DEFER on a forward P/E check, with undated triggers.
- **Edition B (Oct 18):** WATCH-DEFER on a five-year FCFF DCF ($197.17 / $214.73 / $227.49), with dated triggers.
- **This system:** feeds that value range into the client's mandate. Edition B asked *what ACN is worth*; this system asks *whether ACN belongs in this portfolio, at what size and price*. [Brandon: one sentence on what changed in your thinking.]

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
- **Edition B's INITIATE trigger was "price at or below about $197".** The mandate's entry price is $204.36 in the base case but $188.67 in the low case. [Brandon: what this means for your trigger.]
- **AI extraction** (live, Dec 8): FY2027 guidance of 3%–6% local-currency growth, FX flat, tax 24.5%–26.5%. These match the human-verified drivers exactly. The operating margin was missing in both runs and was filled from the verified 16.0%.

## 4. What the system cannot establish

1. **Which equity premium is right.** The DCF requires 10.56% (5.11% + 1.09 × 5.0%); the mandate credits 8.76% (5.26% + 3.5%). Removing the gap either way puts ACN in the portfolio:

   | Reconciliation | Values | ACN weight |
   |---|---|---|
   | Mandate uses the DCF's Ke | unchanged | 0% / 0% / **6%** |
   | DCF uses the mandate's premium | **$243.94 / $266.00 / $282.17** | **6% / 8% / 8%** |

   [Brandon: which premium you rely on and why, or how the decision is made robust to it.]
2. **Whether Accenture delivers its guidance**, including Consulting demand under AI substitution.
3. **Capex.** The 8-K guides $900M, while the model uses 0.85% of revenue (about $645M). [Brandon: your decision.]
4. **The client's true risk tolerance, and tax or account effects.**

## 5. Triggers the system can measure

[Brandon: choose the triggers, with thresholds and dates.] What the system recomputes:
- the ACN price against the entry prices ($188.67 / $204.36 / $215.76);
- new guidance, by re-running the AI extraction on the next 8-K. Q1 FY2027 results are expected in [Brandon: date];
- the equity premium or 10-yr yield (the cross-component check);
- the mandate limits.

Edition B's dated triggers for reference: organic growth ≥ 4% for two quarters with Consulting book-to-bill ≥ 1.0 (Q1 FY27 in Dec 2026, Q2 in Mar 2027); AVOID if organic growth < 2% or a new optimization program on the FY2025 scale.

## 6. Validation and limits (summary)

- **82 tests pass.** The rebuilt DCF reproduces every Edition B number; the sleeve reproduces Project 2's portfolio when ACN is excluded.
- **Cross-component test:** the premium contradiction above; shared-price look-ahead refused.
- **Cold run** from a fresh clone: 7/7 steps passed.
- **Locked Changed-Input Record:** [Brandon: one line from §5 of `docs/validation-and-ai-use.md`].
- **Main limits:** terminal value is 71.9% of EV; mixed-time inputs; a 59-month risk window; the model is a reconstruction. Full list: `docs/validation-and-ai-use.md` §4.
