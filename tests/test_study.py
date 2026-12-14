"""Unit tests for Macro Policy Event Study and reporting."""

from pathlib import Path

from macro_event_study.reporting import export_event_study_reports
from macro_event_study.study import run_macro_event_study


def test_event_study_statistically_significant_iv_crush(tmp_path: Path) -> None:
    bundle = run_macro_event_study(seed=2026)
    assert len(bundle.events) == 24
    assert len(bundle.window_points) == 24 * 11
    for stat in bundle.cb_stats:
        assert float(stat["Avg Post-Event IV Crush (pts)"]) > 0.5
        assert float(stat["IV Crush p-value"]) < 0.01

    xlsx_path, html_path, pbi_dir = export_event_study_reports(bundle, tmp_path)
    assert xlsx_path.exists()
    assert html_path.exists()
    assert (pbi_dir / "fact_event_window.csv").exists()
    assert (pbi_dir / "dim_policy_events.csv").exists()
