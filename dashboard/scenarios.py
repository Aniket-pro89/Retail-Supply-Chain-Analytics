"""Illustrative, constrained scenario arithmetic — NOT predictive causal estimates.

The model converts a user-defined change in an *assumed* cost or recovery rate
into mechanical annualized arithmetic. It does NOT estimate achievable savings.
"""
import math
import pandas as pd


def logistics_scenario(
    delivered_orders: int, freight_spend: float, *,
    freight_saving_pct: float = 0.0, implementation_cost: float = 0.0,
):
    """Apply a hypothetical freight cost reduction to the *selected cohort*.

    Does not assert that higher on-time performance saves freight or returns.
    """
    if not 0 <= freight_saving_pct <= 100:
        raise ValueError("freight_saving_pct must be between 0 and 100")
    if delivered_orders < 0 or freight_spend < 0 or implementation_cost < 0:
        raise ValueError("Spend, order count and implementation cost must be nonnegative")
    savings = freight_spend * freight_saving_pct / 100
    return {
        "delivered_orders": int(delivered_orders),
        "baseline_freight": float(freight_spend),
        "hypothetical_rate": float(freight_saving_pct),
        "gross_saving": savings,
        "one_off_cost": float(implementation_cost),
        "net_saving": savings - implementation_cost,
        "break_even_pct": (implementation_cost / freight_spend * 100)
            if freight_spend > 0 else float("nan"),
    }


def inventory_scenario(
    snapshot_stock_value: float, *, working_capital_release_pct: float = 0.0,
    unit_holding_cost_pct_annual: float = 0.0
):
    """Simple *hypothetical* cost-of-carry arithmetic on current stock valuation.

    No stock movement, stockout, forecast or fulfillment modeling is implied.
    """
    if snapshot_stock_value < 0:
        raise ValueError("Inventory value must be nonnegative")
    if not 0 <= working_capital_release_pct <= 100:
        raise ValueError("working_capital_release_pct must be between 0 and 100")
    if not 0 <= unit_holding_cost_pct_annual <= 100:
        raise ValueError("unit_holding_cost_pct_annual must be between 0 and 100")
    release = snapshot_stock_value * working_capital_release_pct / 100
    return {
        "stock_value": float(snapshot_stock_value),
        "assumed_reduction_pct": float(working_capital_release_pct),
        "illustrative_capital_release": release,
        "assumed_carry_rate_pct": float(unit_holding_cost_pct_annual),
        "illustrative_annual_carry_reduction": release * unit_holding_cost_pct_annual / 100,
        "remaining_inventory_value": snapshot_stock_value - release,
    }
