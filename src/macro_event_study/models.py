"""Domain models for macro policy event studies."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class PolicyEventSummary:
    """Event-level summary metrics for one RBI MPC or US FOMC announcement."""

    event_id: str
    central_bank: str  # 'RBI_MPC' or 'US_FOMC'
    event_date: str
    rate_decision_bps: int
    surprise_bps: int
    vix_t_minus_5: float
    vix_t_minus_1: float
    vix_t_plus_1: float
    iv_buildup_pts: float
    iv_crush_pts: float
    implied_move_pct: float
    realized_move_pct: float
    short_straddle_pnl_pct: float


@dataclass(frozen=True)
class WindowPoint:
    """Relative-day (`T-5`..`T+5`) observation for an event."""

    event_id: str
    central_bank: str
    rel_day: int
    spot: float
    vix: float
    cum_spot_return_pct: float
    vix_change_from_t0_minus_5: float


@dataclass
class EventStudyBundle:
    """Complete event-study results for reporting and BI exports."""

    events: list[PolicyEventSummary] = field(default_factory=list)
    window_points: list[WindowPoint] = field(default_factory=list)
    cb_stats: list[dict[str, object]] = field(default_factory=list)
