"""Pure specialty coffee calculation utilities (strictly zero-safe and partial-data-safe)."""

from __future__ import annotations

from datetime import date


def compute_brew_ratio(dose_g: float | None, yield_g: float | None) -> float | None:
    """Compute yield / dose ratio (e.g., 36g / 18g = 2.0 -> 1:2.0).

    Returns None whenever dose_g or yield_g is missing or <= 0.
    """
    if dose_g is None or yield_g is None or dose_g <= 0 or yield_g <= 0:
        return None
    return round(yield_g / dose_g, 2)


def compute_avg_flow_rate(yield_g: float | None, duration_s: float | None) -> float | None:
    """Compute average flow rate in g/s.

    Returns None whenever yield_g or duration_s is missing or <= 0.
    """
    if yield_g is None or duration_s is None or yield_g <= 0 or duration_s <= 0:
        return None
    return round(yield_g / duration_s, 2)


def compute_estimated_cup_cost(
    dose_g: float | None,
    bag_price: float | None,
    bag_initial_weight_g: float | None,
) -> float | None:
    """Compute estimated coffee cost per cup from bag price and initial weight.

    Returns None when any required input is missing or non-positive.
    """
    if (
        dose_g is None
        or bag_price is None
        or bag_initial_weight_g is None
        or dose_g <= 0
        or bag_price < 0
        or bag_initial_weight_g <= 0
    ):
        return None
    return round((dose_g / bag_initial_weight_g) * bag_price, 2)


def compute_days_since_roast(
    roast_date: date | None, reference_date: date | None = None
) -> int | None:
    """Compute days elapsed since roast date. Returns None if roast_date is absent or in the future."""
    if roast_date is None:
        return None
    ref = reference_date or date.today()
    delta = (ref - roast_date).days
    return max(0, delta) if delta >= 0 else None


def apply_stock_delta(
    current_remaining_g: float | None,
    delta_g: float,
    initial_weight_g: float | None = None,
) -> float | None:
    """Adjust estimated remaining weight by delta_g (negative to consume, positive to restore).

    Clamps to >= 0 and <= initial_weight_g (when initial_weight_g is known).
    Returns None if remaining weight is not tracked.
    """
    if current_remaining_g is None:
        return None
    updated = round(current_remaining_g + delta_g, 1)
    if updated < 0.0:
        updated = 0.0
    if initial_weight_g is not None and initial_weight_g > 0 and updated > initial_weight_g:
        updated = round(initial_weight_g, 1)
    return updated


def compute_estimated_remaining_cost(
    remaining_weight_g: float | None,
    bag_price: float | None,
    bag_initial_weight_g: float | None,
) -> float | None:
    """Estimate monetary value remaining in a coffee bag."""
    if (
        remaining_weight_g is None
        or bag_price is None
        or bag_initial_weight_g is None
        or remaining_weight_g < 0
        or bag_price < 0
        or bag_initial_weight_g <= 0
    ):
        return None
    return round((remaining_weight_g / bag_initial_weight_g) * bag_price, 2)
