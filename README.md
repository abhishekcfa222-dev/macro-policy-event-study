# Macro Policy Event Study: RBI MPC & US FOMC vs. India VIX & NIFTY Straddles

An empirical event-study engine quantifying how central bank policy announcements (**RBI MPC** and **US FOMC**) impact **India VIX**, **NIFTY 50 ATM Straddle pricing**, **implied vs. realized event moves**, and **post-announcement IV crush**.

## Key Capabilities
- **Event-Window Analytics (`T-5` to `T+5`):** Tracks pre-event volatility build-up, announcement-day spot jumps, and post-event IV crush across 24 policy events.
- **Implied vs. Realized Move Calibration:** Compares ATM Straddle breakeven (`~0.8 * Straddle / Spot`) against realized `T-1 -> T+1` absolute returns.
- **Statistical Hypothesis Testing:** Runs one-sample t-tests (`scipy.stats.ttest_1samp`) on IV crush and short-straddle event returns.
- **Automated Deliverables:** Formatted **Excel** (`macro_event_study_report.xlsx`), **Interactive HTML/SVG Dashboard**, **Executive PDF**, **Interview Study Guide PDF**, and **Power BI** CSVs.

## Quickstart
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
pytest
python scripts/run_event_study.py
python scripts/generate_pdfs.py
```
