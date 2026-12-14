"""Fair previous-period comparisons and data completeness information."""
from datetime import timedelta
import math
import pandas as pd
from analytics import filtered, headline, safe_div


def comparison(model, *, start, end, filters=None):
    """Compare a completed-order cohort to the immediately preceding equal days.

    Computes same-length *calendar* windows, not previous calendar month.
    If the reference window is outside the recorded sample, mark unqualified.
    """
    filters = filters or {}
    start, end = pd.Timestamp(start).normalize(), pd.Timestamp(end).normalize()
    if end < start:
        raise ValueError("End date must be >= start date")
    n_days = (end - start).days + 1
    reference_end = start - pd.Timedelta(days=1)
    reference_start = reference_end - pd.Timedelta(days=n_days-1)
    coverage_start = model["sales"]["order_date"].min().normalize()
    coverage_end = model["sales"]["order_date"].max().normalize()
    qualified = bool(reference_start >= coverage_start and end <= coverage_end)
    this = headline(filtered(model, start=start, end=end, **filters))
    prior = headline(filtered(model, start=reference_start, end=reference_end, **filters))
    growth = {}
    for key in ("revenue", "profit", "orders", "aov", "discounts"):
        prev = prior[key]
        growth[key] = safe_div(this[key] - prev, abs(prev)) if qualified and prev > 0 else float("nan")
    growth["margin_pp"] = 100 * (this["margin"] - prior["margin"]) if qualified and pd.notna(this["margin"]) and pd.notna(prior["margin"]) else float("nan")
    return {
        "current": this, "previous": prior, "growth": growth,
        "current_start": start.date(), "current_end": end.date(),
        "reference_start": reference_start.date(), "reference_end": reference_end.date(),
        "qualified": qualified, "days": n_days,
        "note": "Equal-length, adjacent calendar-day comparison. Matching filters apply to both windows. Blank if preceding window falls outside available data.",
    }


def monthly_growth(sales):
    """Monthly revenue and MoM growth (partial months are explicitly indicated)."""
    if sales.empty:
        return pd.DataFrame(columns=["month","revenue","orders","previous_revenue","mom_growth"])
    frame = (sales.assign(month=sales["order_date"].dt.to_period("M"))
             .groupby("month", as_index=False).agg(revenue=("net_amount", "sum"),
                                                orders=("order_id", "nunique"))
             .sort_values("month"))
    frame["previous_revenue"] = frame["revenue"].shift(1)
    frame["mom_growth"] = (frame["revenue"] - frame["previous_revenue"]) / frame["previous_revenue"].where(frame["previous_revenue"].gt(0))
    # Never interpolate missing months; show only available observed months and
    # label partial date periods in the UI.
    frame["month"] = frame["month"].astype(str)
    return frame


def percent_delta(value):
    if pd.isna(value):
        return "N/A"
    return f"{value:+.1%}"


def pp_delta(value):
    if pd.isna(value):
        return "N/A"
    return f"{value:+.1f} pp"
