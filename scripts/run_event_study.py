"""CLI runner for Macro Policy Event Study."""

from __future__ import annotations

from pathlib import Path

from macro_event_study.reporting import export_event_study_reports
from macro_event_study.study import run_macro_event_study


def main() -> None:
    bundle = run_macro_event_study()
    project_root = Path(__file__).resolve().parent.parent
    xlsx_path, html_path, pbi_dir = export_event_study_reports(bundle, project_root / "outputs")

    print("\n=== Macro Policy Event Study Summary (24 Announcements) ===")
    for row in bundle.cb_stats:
        print(
            f"  {row['Central Bank']:<10} | IV Buildup: +{row['Avg Pre-Event IV Build-up (pts)']} pts "
            f"| IV Crush: -{row['Avg Post-Event IV Crush (pts)']} pts (t={row['IV Crush t-stat']}, p={row['IV Crush p-value']}) "
            f"| Implied: {row['Avg Implied Move (%)']}% vs Realized: {row['Avg Realized Move (%)']}% "
            f"| Straddle Win: {row['Short Straddle Win Rate (%)']}%"
        )
    print(f"\nExcel Report   : {xlsx_path}")
    print(f"HTML Dashboard : {html_path}")
    print(f"Power BI CSVs  : {pbi_dir}")


if __name__ == "__main__":
    main()
