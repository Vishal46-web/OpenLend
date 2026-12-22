
"""Loan part-prepayment calculations."""

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

from openlend.calculations import (
    calculate_emi,
    calculate_amortization_schedule,
)


@dataclass(frozen=True)
class PrepaymentResult:
    """Results of a loan part-prepayment simulation."""

    outstanding_balance: Decimal
    prepayment_amount: Decimal
    original_emi: Decimal
    revised_emi: Decimal
    original_tenure_months: int
    revised_tenure_months: int
    original_total_interest: Decimal
    emi_reduction_total_interest: Decimal
    tenure_reduction_total_interest: Decimal
    interest_saved_with_emi_reduction: Decimal
    interest_saved_with_tenure_reduction: Decimal


def _validate_money(value: Decimal, name: str) -> None:
    if not isinstance(value, Decimal):
        raise TypeError(f"{name} must be a Decimal.")

    if not value.is_finite():
        raise ValueError(f"{name} must be finite.")

    if value <= 0:
        raise ValueError(f"{name} must be greater than zero.")


def _round_money(value: Decimal) -> Decimal:
    return value.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )


def _calculate_fixed_emi_interest(
    balance: Decimal,
    annual_interest_rate: Decimal,
    emi: Decimal,
) -> tuple[int, Decimal]:
    """Calculate payoff tenure and interest using a fixed EMI."""

    monthly_rate = annual_interest_rate / Decimal("1200")
    months = 0
    total_interest = Decimal("0.00")

    while balance > 0:
        months += 1

        interest = _round_money(balance * monthly_rate)
        total_interest += interest

        principal_component = emi - interest

        if principal_component <= 0:
            raise ValueError(
                "EMI is insufficient to reduce the outstanding balance."
            )

        principal_component = min(principal_component, balance)
        balance = _round_money(balance - principal_component)

    return months, _round_money(total_interest)


def simulate_part_prepayment(
    outstanding_balance: Decimal,
    annual_interest_rate: Decimal,
    remaining_tenure_months: int,
    prepayment_amount: Decimal,
) -> PrepaymentResult:
    """Compare EMI reduction and tenure reduction after prepayment."""

    _validate_money(outstanding_balance, "Outstanding balance")
    _validate_money(prepayment_amount, "Prepayment amount")

    if not isinstance(annual_interest_rate, Decimal):
        raise TypeError("Interest rate must be a Decimal.")

    if not annual_interest_rate.is_finite():
        raise ValueError("Interest rate must be finite.")

    if annual_interest_rate < 0:
        raise ValueError("Interest rate cannot be negative.")

    if (
        isinstance(remaining_tenure_months, bool)
        or not isinstance(remaining_tenure_months, int)
    ):
        raise TypeError("Remaining tenure must be an integer.")

    if remaining_tenure_months <= 0:
        raise ValueError("Remaining tenure must be greater than zero.")

    balance = _round_money(outstanding_balance)
    prepayment = _round_money(prepayment_amount)

    if prepayment >= balance:
        raise ValueError(
            "Prepayment must be less than the outstanding balance."
        )

    revised_balance = _round_money(balance - prepayment)

    original_schedule = calculate_amortization_schedule(
        balance,
        annual_interest_rate,
        remaining_tenure_months,
    )

    revised_schedule = calculate_amortization_schedule(
        revised_balance,
        annual_interest_rate,
        remaining_tenure_months,
    )

    original_emi = original_schedule[0].emi
    revised_emi = revised_schedule[0].emi

    original_interest = sum(
        (row.interest for row in original_schedule),
        Decimal("0.00"),
    )

    emi_reduction_interest = sum(
        (row.interest for row in revised_schedule),
        Decimal("0.00"),
    )

    revised_tenure, tenure_reduction_interest = (
        _calculate_fixed_emi_interest(
            revised_balance,
            annual_interest_rate,
            original_emi,
        )
    )

    return PrepaymentResult(
        outstanding_balance=balance,
        prepayment_amount=prepayment,
        original_emi=original_emi,
        revised_emi=revised_emi,
        original_tenure_months=remaining_tenure_months,
        revised_tenure_months=revised_tenure,
        original_total_interest=_round_money(original_interest),
        emi_reduction_total_interest=_round_money(
            emi_reduction_interest
        ),
        tenure_reduction_total_interest=tenure_reduction_interest,
        interest_saved_with_emi_reduction=_round_money(
            original_interest - emi_reduction_interest
        ),
        interest_saved_with_tenure_reduction=_round_money(
            original_interest - tenure_reduction_interest
        ),
    )
