"""Macro policy event-study engine (RBI MPC & US FOMC vs. India VIX & NIFTY Straddles)."""

from __future__ import annotations

import math
from datetime import date, timedelta

import numpy as np
import pandas as pd
from scipy.stats import ttest_1samp

from macro_event_study.models import EventStudyBundle, PolicyEventSummary, WindowPoint


def run_macro_event_study(seed: int = 2026) -> EventStudyBundle:
    """Simulate and analyze 24 central bank policy events (12 RBI MPC, 12 US FOMC) over T-5..T+5."""
    rng = np.random.default_rng(seed)

    events: list[PolicyEventSummary] = []
    window_points: list[WindowPoint] = []

    base_date = date(2024, 2, 8)
    for idx in range(24):
        cb = "RBI_MPC" if idx % 2 == 0 else "US_FOMC"
        ev_date = base_date + timedelta(days=idx * 28)
        ev_id = f"{cb}_{ev_date.isoformat()}"

        surprise_bps = int(rng.choice([0, 0, 0, 25, -25], p=[0.45, 0.2, 0.15, 0.1, 0.1]))
        rate_decision = int(rng.choice([0, -25, 25], p=[0.6, 0.25, 0.15]))

        spot_base = 22000.0 + idx * 140.0 + float(rng.normal(0, 180))
        vix_base = 13.8 + float(rng.uniform(-1.5, 2.2))

        # Build T-5 .. T+5 daily path
        spots = {}
        vixs = {}
        cur_spot = spot_base
        cur_vix = vix_base

        for rel in range(-5, 6):
            if rel < 0:
                # Pre-event uncertainty lifts India VIX steadily
                cur_vix += float(rng.uniform(0.22, 0.48)) if cb == "RBI_MPC" else float(rng.uniform(0.15, 0.35))
                cur_spot *= math.exp(float(rng.normal(0.0003, 0.006)))
            elif rel == 0:
                # Policy announcement day: spot reacts to surprise, IV starts compressing
                jump = float(rng.normal(0.0, 0.009)) - (surprise_bps / 10_000.0) * 1.4
                cur_spot *= math.exp(jump)
                crush = float(rng.uniform(0.9, 1.7)) if surprise_bps == 0 else float(rng.uniform(0.4, 1.0))
                cur_vix = max(cur_vix - crush, 9.5)
            elif rel == 1:
                # Post-event T+1 follow-through + full IV crush
                cur_spot *= math.exp(float(rng.normal(0.0004, 0.0065)))
                cur_vix = max(cur_vix - float(rng.uniform(0.4, 1.1)), 9.5)
            else:
                cur_spot *= math.exp(float(rng.normal(0.0004, 0.0065)))
                cur_vix = max(cur_vix + float(rng.normal(-0.05, 0.25)), 9.5)

            spots[rel] = round(cur_spot, 2)
            vixs[rel] = round(cur_vix, 2)

        for rel in range(-5, 6):
            window_points.append(
                WindowPoint(
                    event_id=ev_id,
                    central_bank=cb,
                    rel_day=rel,
                    spot=spots[rel],
                    vix=vixs[rel],
                    cum_spot_return_pct=round(((spots[rel] / spots[-5]) - 1.0) * 100.0, 3),
                    vix_change_from_t0_minus_5=round(vixs[rel] - vixs[-5], 2),
                )
            )

        # Implied 2-day event move from 7-DTE ATM straddle approximation: sqrt(2/252) * VIX * 0.8 * 1.25
        implied_move_pct = round(vixs[-1] * math.sqrt(2.0 / 252.0) * 1.08, 2)
        realized_move_pct = round(abs((spots[1] / spots[-1]) - 1.0) * 100.0, 2)
        # Short straddle PnL % of straddle credit: positive when realized < implied + IV crush
        iv_buildup = round(vixs[-1] - vixs[-5], 2)
        iv_crush = round(vixs[-1] - vixs[1], 2)
        straddle_pnl_pct = round(((implied_move_pct - realized_move_pct) / max(implied_move_pct, 0.5)) * 45.0 + iv_crush * 6.0 - 4.0, 2)

        events.append(
            PolicyEventSummary(
                event_id=ev_id,
                central_bank=cb,
                event_date=ev_date.isoformat(),
                rate_decision_bps=rate_decision,
                surprise_bps=surprise_bps,
                vix_t_minus_5=vixs[-5],
                vix_t_minus_1=vixs[-1],
                vix_t_plus_1=vixs[1],
                iv_buildup_pts=iv_buildup,
                iv_crush_pts=iv_crush,
                implied_move_pct=implied_move_pct,
                realized_move_pct=realized_move_pct,
                short_straddle_pnl_pct=straddle_pnl_pct,
            )
        )

    ev_df = pd.DataFrame([e.__dict__ for e in events])
    cb_stats: list[dict[str, object]] = []
    for cb_name, grp in ev_df.groupby("central_bank"):
        t_stat, p_val = ttest_1samp(grp["iv_crush_pts"].to_numpy(dtype=float), 0.0)
        cb_stats.append(
            {
                "Central Bank": cb_name,
                "Events": int(len(grp)),
                "Avg Pre-Event IV Build-up (pts)": round(float(grp["iv_buildup_pts"].mean()), 2),
                "Avg Post-Event IV Crush (pts)": round(float(grp["iv_crush_pts"].mean()), 2),
                "IV Crush t-stat": round(float(t_stat), 2),
                "IV Crush p-value": round(float(p_val), 5),
                "Avg Implied Move (%)": round(float(grp["implied_move_pct"].mean()), 2),
                "Avg Realized Move (%)": round(float(grp["realized_move_pct"].mean()), 2),
                "Short Straddle Win Rate (%)": round(float((grp["short_straddle_pnl_pct"] > 0).mean() * 100.0), 1),
                "Avg Short Straddle PnL (%)": round(float(grp["short_straddle_pnl_pct"].mean()), 2),
            }
        )

    return EventStudyBundle(events=events, window_points=window_points, cb_stats=cb_stats)
