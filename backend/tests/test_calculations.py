"""Unit tests for pure coffee domain calculations (zero-safety & edge cases)."""

from __future__ import annotations

from datetime import date

from app.services.calculations import (
    apply_stock_delta,
    compute_avg_flow_rate,
    compute_brew_ratio,
    compute_days_since_roast,
    compute_estimated_cup_cost,
    compute_estimated_remaining_cost,
)


def test_compute_brew_ratio_normal_and_edge_cases() -> None:
    assert compute_brew_ratio(18.0, 36.0) == 2.0
    assert compute_brew_ratio(18.0, 45.0) == 2.5
    assert compute_brew_ratio(15.0, 250.0) == 16.67
    # Zero or missing values must never raise ZeroDivisionError or return invalid ratio
    assert compute_brew_ratio(0.0, 36.0) is None
    assert compute_brew_ratio(-5.0, 36.0) is None
    assert compute_brew_ratio(18.0, 0.0) is None
    assert compute_brew_ratio(None, 36.0) is None
    assert compute_brew_ratio(18.0, None) is None


def test_compute_avg_flow_rate_zero_safe() -> None:
    assert compute_avg_flow_rate(36.0, 27.0) == 1.33
    assert compute_avg_flow_rate(36.0, 0.0) is None
    assert compute_avg_flow_rate(0.0, 27.0) is None
    assert compute_avg_flow_rate(None, 27.0) is None
    assert compute_avg_flow_rate(36.0, None) is None


def test_compute_estimated_cup_cost() -> None:
    # 18g out of 250g bag costing 14.00 EUR -> 1.01 EUR
    assert compute_estimated_cup_cost(18.0, 14.0, 250.0) == 1.01
    assert compute_estimated_cup_cost(18.0, 0.0, 250.0) == 0.0
    assert compute_estimated_cup_cost(0.0, 14.0, 250.0) is None
    assert compute_estimated_cup_cost(18.0, 14.0, 0.0) is None
    assert compute_estimated_cup_cost(18.0, None, 250.0) is None


def test_compute_days_since_roast() -> None:
    ref = date(2026, 11, 28)
    assert compute_days_since_roast(date(2026, 11, 18), reference_date=ref) == 10
    assert compute_days_since_roast(date(2026, 11, 28), reference_date=ref) == 0
    assert compute_days_since_roast(date(2026, 12, 1), reference_date=ref) is None
    assert compute_days_since_roast(None, reference_date=ref) is None


def test_apply_stock_delta_clamping() -> None:
    assert apply_stock_delta(250.0, -18.0, 250.0) == 232.0
    assert apply_stock_delta(10.0, -18.0, 250.0) == 0.0
    assert apply_stock_delta(240.0, 25.0, 250.0) == 250.0
    assert apply_stock_delta(None, -18.0, 250.0) is None


def test_compute_estimated_remaining_cost() -> None:
    assert compute_estimated_remaining_cost(125.0, 14.0, 250.0) == 7.0
    assert compute_estimated_remaining_cost(0.0, 14.0, 250.0) == 0.0
    assert compute_estimated_remaining_cost(125.0, 14.0, 0.0) is None
