"""Generate Executive Overview PDF and Interview Study Guide PDF for Macro Event Study."""

from __future__ import annotations

from pathlib import Path

from fpdf import FPDF

from macro_event_study.study import run_macro_event_study


class EventPDF(FPDF):
    doc_title: str = ""

    def header(self) -> None:
        if self.page_no() == 1:
            return
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(100, 116, 139)
        self.cell(0, 6, self.doc_title, align="L")
        self.ln(8)

    def footer(self) -> None:
        self.set_y(-13)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(100, 116, 139)
        self.cell(0, 8, f"Page {self.page_no()}", align="C")

    def banner(self, title: str, subtitle: str) -> None:
        self.set_fill_color(30, 58, 138)
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 15)
        self.cell(0, 12, f"  {title}", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 9.5)
        self.set_text_color(226, 232, 240)
        self.cell(0, 7, f"  {subtitle}", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(15, 23, 42)
        self.ln(5)

    def h2(self, text: str) -> None:
        self.ln(3)
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(30, 58, 138)
        self.cell(0, 7, text, new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(203, 213, 225)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(3)
        self.set_text_color(15, 23, 42)

    def callout(self, title: str, text: str) -> None:
        self.set_fill_color(239, 246, 255)
        self.set_font("Helvetica", "B", 9.5)
        self.multi_cell(0, 5.5, f"{title}\n", fill=True)
        self.set_font("Helvetica", "", 9.2)
        self.multi_cell(0, 5.0, text, fill=True)
        self.ln(3)

    def simple_table(self, headers: list[str], rows: list[list[str]], widths: list[int]) -> None:
        self.set_fill_color(30, 58, 138)
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 8.5)
        for h, w in zip(headers, widths):
            self.cell(w, 7, h, border=1, fill=True)
        self.ln()
        self.set_text_color(15, 23, 42)
        self.set_font("Helvetica", "", 8.3)
        for idx, row in enumerate(rows):
            self.set_fill_color(248, 250, 252) if idx % 2 == 1 else self.set_fill_color(255, 255, 255)
            for val, w in zip(row, widths):
                self.cell(w, 6.5, val, border=1, fill=True)
            self.ln()
        self.ln(3)


def main() -> None:
    bundle = run_macro_event_study()
    out_dir = Path(__file__).resolve().parent.parent / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Executive Overview PDF
    pdf = EventPDF()
    pdf.doc_title = "Macro Policy Event Study - RBI MPC & US FOMC"
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.banner(
        "Macro Policy Event Study: RBI MPC & US FOMC",
        "India VIX Dynamics | ATM Straddle Implied vs. Realized Move | Statistical IV Crush",
    )
    pdf.h2("1. Central Bank Event-Study Statistical Summary (24 Announcements)")
    pdf.simple_table(
        ["Central Bank", "Events", "IV Build-up", "IV Crush", "t-stat", "p-value", "Implied", "Realized", "Win Rate"],
        [
            [
                str(r["Central Bank"]),
                str(r["Events"]),
                f"+{r['Avg Pre-Event IV Build-up (pts)']}",
                f"-{r['Avg Post-Event IV Crush (pts)']}",
                str(r["IV Crush t-stat"]),
                str(r["IV Crush p-value"]),
                f"{r['Avg Implied Move (%)']}%",
                f"{r['Avg Realized Move (%)']}%",
                f"{r['Short Straddle Win Rate (%)']}%",
            ]
            for r in bundle.cb_stats
        ],
        [24, 15, 22, 20, 17, 20, 22, 22, 26],
    )
    pdf.output(str(out_dir / "Project_Overview_and_Results.pdf"))

    # 2. Interview Study Guide PDF
    guide = EventPDF()
    guide.doc_title = "Interview Study Guide - Macro Policy Event Study"
    guide.set_auto_page_break(auto=True, margin=15)
    guide.add_page()
    guide.banner(
        "Interview Study Guide: Macro Policy Event Study",
        "Connecting Macroeconomics & Political Economy to Derivatives Volatility Trading",
    )
    guide.callout(
        "30-Second Elevator Pitch (Memorize This)",
        "Leveraging my macroeconomics background, I built an empirical event-study engine analyzing 24 RBI MPC "
        "and US FOMC announcements over a T-5 to T+5 window. It quantifies pre-event India VIX build-up, tests "
        "post-announcement IV crush with one-sample t-tests, and compares ATM straddle implied moves against "
        "actual realized index moves.",
    )
    guide.h2("Top 5 Interview Questions & Exact Answers")
    qas = [
        (
            "Q1: Why does India VIX rise before RBI MPC/FOMC and collapse right after?",
            "Before a scheduled macro announcement, event uncertainty (rate surprise / hawkish guidance) bids up "
            "short-dated option demand. Once the announcement passes, binary event uncertainty resolves immediately, "
            "causing Implied Volatility to crush even if spot barely moves.",
        ),
        (
            "Q2: How do you calculate the market's implied move from an ATM Straddle?",
            "Using the standard options approximation: Implied 1-sigma move ~ VIX * sqrt(T) * 1.08 (or roughly 0.80 * "
            "ATM Straddle Price / Spot). Comparing implied vs. realized move tells you whether options were overpriced.",
        ),
        (
            "Q3: Why run a one-sample t-test on IV crush?",
            "To verify that the observed post-event IV drop is statistically distinguishable from random daily noise "
            "(p < 0.01) rather than an artifact of a few outlier announcements.",
        ),
        (
            "Q4: When does selling an ATM straddle into RBI MPC lose money?",
            "When an unexpected rate surprise or guidance shift triggers a realized spot jump larger than the "
            "straddle breakeven, causing Gamma losses to overwhelm the Vega gain from IV crush.",
        ),
        (
            "Q5: How does your Political Science / Macro background help on a Risk or Derivatives desk?",
            "Monetary policy, fiscal announcements, and geopolitical shocks drive volatility regimes and cross-asset "
            "correlations. Combining policy intuition with Python/statistics bridges macro narrative and desk risk.",
        ),
    ]
    for q, a in qas:
        guide.callout(q, a)
    guide.output(str(out_dir / "Interview_Study_Guide_Macro_Event_Study.pdf"))
    print("Macro Event Study PDFs generated successfully.")


if __name__ == "__main__":
    main()
