# Data card and lineage

**AI use:** Claude (Anthropic, Claude Code) downloaded the SEC and Yahoo files with the scripts and commands named below and typed the 10-K figures into JSON; I am responsible for checking them.

**Ownership and purpose:** The analysis and the decision are mine (Brandon Oganovich). Education, not investment advice.

No value in this folder is filled, interpolated, smoothed or synthetic. Gaps are reported, not repaired.

## As-of boundary

| Input | As of | Why |
|---|---|---|
| Opening balance sheet (corporate) | 2026-08-31 (FY2026 10-K, filed 2026-10-16) | Edition B valuation date |
| ACN price | 2026-10-16 close, $229.68 | Edition B price; first close on the day the 10-K was public |
| Risk estimates: volatility and correlation (investment) | 59 monthly returns, 2021-11-30 to 2026-09-30 | Project 2's window, unchanged |
| 10-year Treasury yield | 5.26%, observed 2026-09-29, as known on 2026-09-30 (ALFRED vintage) | Project 2's point-in-time signal |

**Mixed-time flag:** the risk data ends 2026-09-30, the price is from 2026-10-16, and the valuation date is 2026-08-31. This was chosen on 2026-12-03 (option "Oct 16 price, Sep 30 risk"), and the app shows it on screen. A Sep 30 valuation would have used a 10-K that wasn't public until Oct 16.

## Files

| File | What it is | Source | Retrieved | Transformation | SHA-256 |
|---|---|---|---|---|---|
| `acn_fy2026_10k.json` | FY2026 balance sheet, income statement, capex and share counts (USD thousands) | SEC EDGAR, Accenture 10-K, accession 0001467373-26-000049 | 2026-12-03 | Typed from `raw/sec_acn_10k_fy2026/R3, R4, R5, R8.htm`; `acn_fcff.load_opening()` checks that the totals tie | `68ef918f…2e01` |
| `raw/sec_acn_10k_fy2026/R3.htm` | Balance sheet | `https://www.sec.gov/Archives/edgar/data/1467373/000146737326000049/R3.htm` | 2026-12-03 | none (exact bytes) | `15999cf0…3e90` |
| `raw/sec_acn_10k_fy2026/R4.htm` | Balance sheet parenthetical (share counts) | same filing, `R4.htm` | 2026-12-03 | none | `95ea083a…0e67` |
| `raw/sec_acn_10k_fy2026/R5.htm` | Income statement | same filing, `R5.htm` | 2026-12-03 | none | `a2ea7a6f…b861` |
| `raw/sec_acn_10k_fy2026/R8.htm` | Cash flow statement | same filing, `R8.htm` | 2026-12-03 | none | `f4c20ab7…f576` |
| `raw/sec_acn_8k_2026-10-01/q4fy26earnings8-kexhibit.htm` | Q4 FY2026 earnings release (8-K Ex. 99.1): FY2027 guidance; quarterly dividend of $1.71 declared | `https://www.sec.gov/Archives/edgar/data/1467373/000146737326000037/q4fy26earnings8-kexhibit.htm` | 2026-12-03 | none | `8a6612ed…28ad` |
| `acn_editionb_drivers.json` | Edition B drivers, cases, cost of capital, memo checkpoints | `ACN-EditionB.md`, Project 1 repo @ 8e39171 | 2026-12-03 | Transcribed; four conventions marked "inferred" (see `REUSED.md`) | `89e1c8ef…755e` |
| `acn_prices.csv` | ACN month-end adjusted close, 2021-10-29 to 2026-09-30 (60 prices) | Yahoo Finance chart API, `adjclose`; `scripts/download_acn_prices.py` | 2026-12-03 21:51 UTC | Last daily adjusted close of each month; refused unless every month is present and the dates equal `prices.csv` | `91ca019d…41da` |
| `raw/yahoo_acn/ACN.json`, `metadata.json` | Raw Yahoo response; download log, Oct 16 close, dividend events | as above | 2026-12-03 | none | `d3dab8a3…93ff` |
| `prices.csv` | Six mandate ETFs + VOO, month-end adjusted close | Project 2 (`data/prices.csv` @ d03e98c), Yahoo Finance | 2026-10-20/22 (Project 2) | Copied unchanged; see `SOURCES_project2.md` | `1f8d978b…003b` |
| `DGS10_vintage_2026-09-30.csv` | 10-year Treasury yield as known on 2026-09-30 | Project 2, ALFRED | 2026-10-29 (Project 2) | Copied unchanged | `213908ba…9ec2` |
| `DGS10_downloaded_2026-10-29.csv` | Same series as of 2026-10-29 (look-ahead demonstration only; never used for the decision) | Project 2, FRED | 2026-10-29 | Copied unchanged | `f3b6b395…5b7b` |

## Cross-checks done

- The 10-K figures reproduce the Edition B bridge exactly: debt $10,111.8M, cash $12,837.8M, investments $940.5M, NCI $1,689.9M, and 595.83M shares.
- Yahoo's unadjusted 2026-10-16 close is $229.68, which matches the Edition B price.
- Yahoo's $1.71 dividend with ex-date 2026-10-13 matches the 8-K.
- Adding ACN leaves the Project 2 risk estimates for the seven funds exactly unchanged (asserted in `acn_sleeve.estimates8`).

## Known gaps and revisions (not repaired)

- **Yahoo's dividend list omits two ACN dividends, ex-dates around Oct 2025 and Jan 2026, $1.63 each.** Adjusted returns for those two months therefore leave out about 0.7% of income each. The effect on the 35.0% annual volatility estimate is small but not zero.
- **Yahoo adjusted closes are revised after every later dividend.** A revision rescales every earlier price by the same factor, so monthly returns don't change. Price levels in `acn_prices.csv` (downloaded Dec 3) are not on the same basis as `prices.csv` (downloaded Oct 20/22).
- **Licensing:** SEC EDGAR filings are public records. Yahoo Finance data is used for education under Yahoo's terms and is not redistributed beyond this repository.
- **Privacy:** no personal data. The retirement client is fictional.
