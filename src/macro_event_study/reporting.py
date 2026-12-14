"""Excel, HTML/SVG dashboard, and Power BI exports for Macro Policy Event Study."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from macro_event_study.models import EventStudyBundle


def _style_sheet(ws) -> None:
    fill = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid")
    font = Font(color="FFFFFF", bold=True, size=10)
    for cell in ws[1]:
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for idx, col in enumerate(ws[1], start=1):
        max_len = len(str(col.value or ""))
        for r in range(2, ws.max_row + 1):
            max_len = max(max_len, len(str(ws.cell(row=r, column=idx).value or "")))
        ws.column_dimensions[get_column_letter(idx)].width = min(max_len + 4, 34)


def _svg_vix_event_profile(window_df: pd.DataFrame) -> str:
    width, height, pad_l, pad_r, pad_t, pad_b = 960, 260, 64, 24, 28, 34
    plot_w = width - pad_l - pad_r
    plot_h = height - pad_t - pad_b

    series = []
    for cb, color in [("RBI_MPC", "#2563eb"), ("US_FOMC", "#d97706")]:
        sub = window_df[window_df["central_bank"] == cb].groupby("rel_day")["vix_change_from_t0_minus_5"].mean()
        series.append((cb, color, [float(sub.loc[d]) for d in range(-5, 6)]))

    all_v = [v for _, _, vals in series for v in vals]
    min_v, max_v = min(all_v), max(all_v)
    pad_v = max((max_v - min_v) * 0.12, 0.2)
    y_min, y_max = min_v - pad_v, max_v + pad_v

    grid = []
    for i in range(5):
        frac = i / 4.0
        y = pad_t + plot_h * (1.0 - frac)
        val = y_min + (y_max - y_min) * frac
        grid.append(
            f'<line x1="{pad_l}" y1="{y:.1f}" x2="{width - pad_r}" y2="{y:.1f}" stroke="#e2e8f0" stroke-width="1"/>'
            f'<text x="{pad_l - 8}" y="{y + 4:.1f}" text-anchor="end" font-size="11" fill="#64748b">{val:+.2f}</text>'
        )

    # Vertical dashed line at T=0 (Policy Day)
    x_t0 = pad_l + (5 / 10) * plot_w
    t0_line = (
        f'<line x1="{x_t0:.1f}" y1="{pad_t}" x2="{x_t0:.1f}" y2="{pad_t + plot_h}" stroke="#dc2626" stroke-dasharray="4,3" stroke-width="1.5"/>'
        f'<text x="{x_t0:.1f}" y="{pad_t + plot_h + 20}" text-anchor="middle" font-size="11" fill="#dc2626">T=0 (Policy Day)</text>'
    )

    lines = []
    legend = []
    for idx, (name, color, vals) in enumerate(series):
        pts = [
            f"{pad_l + (i / 10) * plot_w:.1f},{pad_t + plot_h * (1.0 - (v - y_min) / (y_max - y_min)):.1f}"
            for i, v in enumerate(vals)
        ]
        lines.append(f'<polyline fill="none" stroke="{color}" stroke-width="2.4" points="{" ".join(pts)}"/>')
        lx = pad_l + idx * 140
        legend.append(
            f'<rect x="{lx}" y="6" width="12" height="12" rx="2" fill="{color}"/>'
            f'<text x="{lx + 16}" y="16" font-size="11.5" fill="#1e293b">{name}</text>'
        )

    return f"""
    <div class="section">
      <h2>Average India VIX Path Around Policy Announcements (T-5 to T+5, Change from T-5)</h2>
      <svg viewBox="0 0 {width} {height}" width="100%" height="auto" xmlns="http://www.w3.org/2000/svg">
        {''.join(legend)}{''.join(grid)}{t0_line}{''.join(lines)}
      </svg>
    </div>
    """


def export_event_study_reports(bundle: EventStudyBundle, output_dir: str | Path) -> tuple[Path, Path, Path]:
    """Export Excel workbook, interactive HTML dashboard, and Power BI CSVs."""
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    pbi_dir = out_path / "powerbi"
    pbi_dir.mkdir(parents=True, exist_ok=True)

    cb_df = pd.DataFrame(bundle.cb_stats)
    events_df = pd.DataFrame([e.__dict__ for e in bundle.events])
    window_df = pd.DataFrame([w.__dict__ for w in bundle.window_points])

    cb_df.to_csv(pbi_dir / "dim_cb_summary.csv", index=False)
    events_df.to_csv(pbi_dir / "dim_policy_events.csv", index=False)
    window_df.to_csv(pbi_dir / "fact_event_window.csv", index=False)

    xlsx_path = out_path / "macro_event_study_report.xlsx"
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        cb_df.to_excel(writer, sheet_name="Central Bank Summary", index=False)
        events_df.to_excel(writer, sheet_name="Policy Events", index=False)
        window_df.to_excel(writer, sheet_name="Event Window T-5..T+5", index=False)
        for name in writer.book.sheetnames:
            _style_sheet(writer.book[name])

    html_path = out_path / "macro_event_study_dashboard.html"
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Macro Policy Event Study: RBI MPC &amp; US FOMC</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin: 0; background: #f8fafc; color: #0f172a; }}
    .container {{ max-width: 1120px; margin: 0 auto; padding: 32px 24px; }}
    .header {{ background: linear-gradient(135deg, #0f172a, #1e3a8a); color: #fff; padding: 28px 32px; border-radius: 12px; margin-bottom: 20px; }}
    .header h1 {{ margin: 0 0 8px; font-size: 24px; }}
    .header p {{ margin: 0; color: #cbd5e1; font-size: 14px; }}
    .section {{ background: #fff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 20px 24px; margin-bottom: 20px; }}
    h2 {{ margin: 0 0 12px; font-size: 17px; color: #1e293b; border-bottom: 1px solid #e2e8f0; padding-bottom: 8px; }}
    table.data-table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
    table.data-table th {{ background: #1e3a8a; color: #fff; text-align: left; padding: 8px 10px; }}
    table.data-table td {{ padding: 7px 10px; border-bottom: 1px solid #e2e8f0; }}
    table.data-table tr:nth-child(even) {{ background: #f8fafc; }}
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <h1>Macro Policy Event Study: RBI MPC &amp; US FOMC vs. India VIX</h1>
      <p>24 Policy Announcements &bull; Pre-Event IV Build-up &bull; Post-Announcement IV Crush &amp; Straddle Calibration</p>
    </div>

    <div class="section">
      <h2>Central Bank Event-Study Statistical Summary</h2>
      {cb_df.to_html(index=False, classes="data-table", border=0)}
    </div>

    {_svg_vix_event_profile(window_df)}

    <div class="section">
      <h2>Event-by-Event Breakdown (Implied vs. Realized Move &amp; IV Crush)</h2>
      {events_df.to_html(index=False, classes="data-table", border=0)}
    </div>
  </div>
</body>
</html>
"""
    html_path.write_text(html, encoding="utf-8")
    return xlsx_path, html_path, pbi_dir
