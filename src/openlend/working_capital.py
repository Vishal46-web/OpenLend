
"""Working-capital drawing power calculations.

Supports both the original aggregate-value calculation and detailed
stock/debtor ageing assessments.
"""

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from typing import Iterable


ZERO = Decimal("0")
HUNDRED = Decimal("100")
CENT = Decimal("0.01")


def _amount(value: Decimal | int | float | str, field: str) -> Decimal:
    if isinstance(value, bool):
        raise ValueError(f"{field} must be a valid amount.")
    try:
        result = Decimal(str(value))
    except Exception as exc:
        raise ValueError(f"{field} must be a valid amount.") from exc
    if not result.is_finite() or result < ZERO:
        raise ValueError(f"{field} must be non-negative.")
    return result


def _percentage(value: Decimal | int | float | str, field: str) -> Decimal:
    result = _amount(value, field)
    if result > HUNDRED:
        raise ValueError(f"{field} must be between 0 and 100.")
    return result


def _round(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class StockItem:
    """A stock category or individual stock lot."""

    description: str
    value: Decimal
    age_days: int
    eligible: bool = True


@dataclass(frozen=True)
class DebtorItem:
    """A debtor category or individual receivable."""

    description: str
    value: Decimal
    age_days: int
    eligible: bool = True


@dataclass(frozen=True)
class DrawingPowerResult:
    # Original result fields retained for compatibility.
    stock_value: Decimal
    creditors: Decimal
    net_stock: Decimal
    eligible_debtors: Decimal
    stock_advance_percent: Decimal
    debtor_advance_percent: Decimal
    stock_drawing_power: Decimal
    debtor_drawing_power: Decimal
    total_drawing_power: Decimal
    outstanding_balance: Decimal
    available_drawing_power: Decimal
    excess_drawing: Decimal

    # Detailed assessment fields.
    eligible_stock: Decimal
    ineligible_stock: Decimal
    eligible_debtor_amount: Decimal
    ineligible_debtor_amount: Decimal
    stock_margin_percent: Decimal
    debtor_margin_percent: Decimal
    stock_ageing_limit_days: int | None
    debtor_ageing_limit_days: int | None


def calculate_drawing_power(
    stock_value: Decimal | int | float | str,
    creditors: Decimal | int | float | str,
    eligible_debtors: Decimal | int | float | str,
    stock_advance_percent: Decimal | int | float | str,
    debtor_advance_percent: Decimal | int | float | str,
    outstanding_balance: Decimal | int | float | str = ZERO,
    *,
    stock_items: Iterable[StockItem] | None = None,
    debtor_items: Iterable[DebtorItem] | None = None,
    stock_ageing_limit_days: int | None = None,
    debtor_ageing_limit_days: int | None = None,
    additional_stock_ineligible: Decimal | int | float | str = ZERO,
    additional_debtor_ineligible: Decimal | int | float | str = ZERO,
) -> DrawingPowerResult:
    """Calculate drawing power using aggregate or item-wise information.

    Advance percentage is the percentage of eligible value financed.
    Margin percentage is its complement (100 - advance percentage).

    If item lists are supplied, their values determine the eligible and
    ineligible amounts. Age limits are inclusive: an item exactly at the
    limit remains eligible if its eligible flag is True.
    """

    stock_value = _amount(stock_value, "stock_value")
    creditors = _amount(creditors, "creditors")
    eligible_debtors = _amount(eligible_debtors, "eligible_debtors")
    outstanding_balance = _amount(outstanding_balance, "outstanding_balance")
    stock_advance_percent = _percentage(
        stock_advance_percent, "stock_advance_percent"
    )
    debtor_advance_percent = _percentage(
        debtor_advance_percent, "debtor_advance_percent"
    )
    additional_stock_ineligible = _amount(
        additional_stock_ineligible, "additional_stock_ineligible"
    )
    additional_debtor_ineligible = _amount(
        additional_debtor_ineligible, "additional_debtor_ineligible"
    )

    for name, limit in (
        ("stock_ageing_limit_days", stock_ageing_limit_days),
        ("debtor_ageing_limit_days", debtor_ageing_limit_days),
    ):
        if limit is not None and (
            isinstance(limit, bool) or not isinstance(limit, int) or limit < 0
        ):
            raise ValueError(f"{name} must be a non-negative integer or None.")

    def assess_items(items, limit, field_name):
        eligible_total = ZERO
        ineligible_total = ZERO

        for item in items:
            value = _amount(item.value, f"{field_name}.value")
            if isinstance(item.age_days, bool) or not isinstance(item.age_days, int):
                raise ValueError(f"{field_name}.age_days must be an integer.")
            if item.age_days < 0:
                raise ValueError(f"{field_name}.age_days must be non-negative.")

            passes_age = limit is None or item.age_days <= limit
            if item.eligible and passes_age:
                eligible_total += value
            else:
                ineligible_total += value

        return eligible_total, ineligible_total

    if stock_items is not None:
        eligible_stock, ageing_ineligible_stock = assess_items(
            stock_items, stock_ageing_limit_days, "stock_items"
        )
        ineligible_stock = ageing_ineligible_stock + additional_stock_ineligible
        assessed_stock = eligible_stock + ineligible_stock
    else:
        ineligible_stock = additional_stock_ineligible
        eligible_stock = max(stock_value - ineligible_stock, ZERO)
        assessed_stock = stock_value

    if debtor_items is not None:
        eligible_debtor_amount, ageing_ineligible_debtors = assess_items(
            debtor_items, debtor_ageing_limit_days, "debtor_items"
        )
        ineligible_debtor_amount = (
            ageing_ineligible_debtors + additional_debtor_ineligible
        )
    else:
        eligible_debtor_amount = eligible_debtors
        ineligible_debtor_amount = additional_debtor_ineligible

    # Creditors are deducted from eligible stock before applying the advance rate.
    net_stock = max(eligible_stock - creditors, ZERO)

    stock_dp = _round(net_stock * stock_advance_percent / HUNDRED)
    debtor_dp = _round(
        eligible_debtor_amount * debtor_advance_percent / HUNDRED
    )

    total_dp = max(stock_dp + debtor_dp, ZERO)
    available_dp = max(total_dp - outstanding_balance, ZERO)
    excess_drawing = max(outstanding_balance - total_dp, ZERO)

    return DrawingPowerResult(
        stock_value=_round(assessed_stock),
        creditors=_round(creditors),
        net_stock=_round(net_stock),
        eligible_debtors=_round(eligible_debtor_amount),
        stock_advance_percent=_round(stock_advance_percent),
        debtor_advance_percent=_round(debtor_advance_percent),
        stock_drawing_power=stock_dp,
        debtor_drawing_power=debtor_dp,
        total_drawing_power=_round(total_dp),
        outstanding_balance=_round(outstanding_balance),
        available_drawing_power=_round(available_dp),
        excess_drawing=_round(excess_drawing),
        eligible_stock=_round(eligible_stock),
        ineligible_stock=_round(ineligible_stock),
        eligible_debtor_amount=_round(eligible_debtor_amount),
        ineligible_debtor_amount=_round(ineligible_debtor_amount),
        stock_margin_percent=_round(HUNDRED - stock_advance_percent),
        debtor_margin_percent=_round(HUNDRED - debtor_advance_percent),
        stock_ageing_limit_days=stock_ageing_limit_days,
        debtor_ageing_limit_days=debtor_ageing_limit_days,
    )
