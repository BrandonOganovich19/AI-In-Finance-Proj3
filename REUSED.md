# Reused and repaired work

**AI use:** I used Claude (Anthropic, Claude Code) to inspect my earlier projects, rebuild the Edition B FCFF model and write its tests. The drivers, the call and the analysis are mine.

**Ownership and purpose:** The analysis and the decision are mine (Brandon Oganovich). This is education, not investment advice.

The capstone spec says to reuse and repair earlier work and disclose it. This file lists every reused piece, where it came from, and whether it was changed.

| Capstone file | Came from | Status | Evidence |
|---|---|---|---|
| `app/corporate/accenture_proforma.py` | Project 1, Lab 10 three-statement engine, [FIN43900-Project-1 @ 8e39171](https://github.com/BrandonOganovich19/FIN43900-Project-1/blob/8e39171a32bc05cf2ed11830b072e7077e73382c/accenture_proforma.py) | **Reused unchanged.** Driven by swapping its inputs, never by editing it | `tests/test_acn_fcff.py::test_lab10_engine_file_is_byte_identical_to_project_1` (SHA-256 in `tests/lab10_engine.sha256`); it still gives its own known answer, $182.00 |
| `app/corporate/acn_fcff.py` | Project 1, Edition B FCFF DCF (`ACN_EditionB_fcff.py`) | **Repaired: reconstructed.** The original file was never committed to the Project 1 repository and is not on my computer. Rebuilt on 2026-12-03 from the memo's stated drivers, the Lab 10 engine and the FY2026 10-K | Reproduces every number the Edition B memo prints: $197.17 / $214.73 / $227.49, PV of FCFF $35,440.0M, PV of terminal value $90,525.8M, EV $125,965.7M, equity $127,942.4M, all nine WACC x growth cells, reverse DCF 4.96%. `tests/test_acn_fcff.py`, `results/acn_fcff_output.txt` |
| `data/acn_editionb_drivers.json` | Edition B memo (`ACN-EditionB.md`), sections 6 and 8 | Transcribed. Four conventions the memo does not state are marked **inferred** | See "Inferred conventions" below |
| `data/acn_fy2026_10k.json`, `data/raw/sec_acn_10k_fy2026/` | Accenture FY2026 Form 10-K, SEC EDGAR, accession 0001467373-26-000049 | Typed from the SEC pages saved in `data/raw/`, retrieved 2026-12-03 | Totals tie (`load_opening` refuses otherwise) |

| `app/investment/engine.py` | Project 2 calculation engine, [AI_In_Finance_Purdue_Proj2 @ d03e98c](https://github.com/BrandonOganovich19/AI_In_Finance_Purdue_Proj2/blob/d03e98cfb457d43beb12a67cc6dcec843e515ab1/engine.py): mandate presets, estimates, 5-point grid, 1-in-20 bad-year loss, growth-first selection, stress run | **Reused unchanged** | `tests/test_integration.py::test_project2_engine_is_byte_identical` |
| `data/prices.csv`, `data/DGS10_*.csv`, `data/SOURCES_project2.md` | Project 2 `data/` @ d03e98c | **Reused unchanged** | `test_project2_data_files_are_unchanged` (hashes match Project 2's `SOURCES.md`) |
| `app/investment/acn_sleeve.py` | New. Extends the Project 2 mandate with one holdable stock, ACN | New code that calls the unchanged engine. Uses Lab 13's single-issuer limit (8%, `mandate.py` `ISSUER_LIMIT`, Weeks 13–14) as ACN's cap | With ACN made unattractive, it reproduces Project 2's portfolio exactly (`test_unattractive_acn_reproduces_project2_portfolio`) |
| Near-retiree mandate | Project 2 memo (`docs/decision-memo.md`), itself rewritten from Lab 13 | Reused as the intended user's mandate | — |

Not reused: Project 2's `app.py` (Streamlit screens) and `coach.py` (an optional chat helper that calls Anthropic; the capstone's AI component uses Purdue GenAI Studio).

## Inferred conventions in the reconstruction

The memo does not state these. I took them from Lab 10 (`accenture_proforma.py`). They are the only values tested that reproduce every memo checkpoint to the cent. Other capex and depreciation choices moved the base value by up to $2.20.

| Convention | Value | Lab 10 source |
|---|---|---|
| Depreciation | 39% of opening PP&E | `ASSUMPTIONS["depreciation_ratio"]` |
| Capex | 0.85% of revenue, every year | `ASSUMPTIONS["capex_ratio"]`, FY2027–FY2030 |
| SG&A / gross profit | Calibrated so base FY2027 operating margin = 16.0%, then −0.3 pt a year; held in the low and high cases | `ASSUMPTIONS["sga_ratio"]` step |
| WACC weights | Market equity (price × exact share count) and book debt; the memo rounds them to 93/7 | Not in Lab 10 (Lab 10 is FCFE); the memo's 10.10% needs exact market weights |

Also used: end-of-year discounting (Lab 10 convention) and the exact share count from the 10-K, 595.833752M (the memo shows 595.8M).

## Not reproduced

- **The FCFE cross-check on the rolled-forward rows ($191.80, memo L186).** It depends on dividend, buyback and financing assumptions the memo does not give. The financing schedule in `acn_editionb_drivers.json` is a placeholder used only to check that the statements balance; it does not enter FCFF.
- **`accenture_ev_multiple.py` (EV/EBIT, $183.74–$216.04, memo L181).** Also never committed. It is a cross-check only and is not rebuilt.
