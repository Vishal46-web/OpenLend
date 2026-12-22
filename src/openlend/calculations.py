
"""Core lending calculations."""

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP


@dataclass(frozen=True)
class AmortizationRow:
    """One instalment in a loan repayment schedule."""

    month: int
    opening_balance: Decimal
    emi: Decimal
    interest: Decimal
    principal: Decimal
    closing_balance: Decimal


def _validate_decimal(value: Decimal, name: str) -> None:
    if not isinstance(value, Decimal):
        raise TypeError(f"{name} must be a Decimal.")

    if not value.is_finite():
        raise ValueError(f"{name} must be a finite number.")


def calculate_emi(
    principal: Decimal,
    annual_interest_rate: Decimal,
    tenure_months: int,
) -> Decimal:
    """Calculate monthly EMI for a reducing-balance loan."""

    _validate_decimal(principal, "Principal")
    _validate_decimal(annual_interest_rate, "Interest rate")

    if isinstance(tenure_months, bool) or not isinstance(tenure_months, int):
        raise TypeError("Tenure must be an integer.")

    if principal <= 0:
        raise ValueError("Principal must be greater than zero.")

    if annual_interest_rate < 0:
        raise ValueError("Interest rate cannot be negative.")

    if tenure_months <= 0:
        raise ValueError("Tenure must be greater than zero.")

    monthly_rate = annual_interest_rate / Decimal("1200")

    if monthly_rate == 0:
        emi = principal / tenure_months
    else:
        factor = (Decimal("1") + monthly_rate) ** tenure_months
        emi = principal * monthly_rate * factor / (factor - 1)

    return emi.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def calculate_amortization_schedule(
    principal: Decimal,
    annual_interest_rate: Decimal,
    tenure_months: int,
) -> list[AmortizationRow]:
    """Generate a monthly reducing-balance repayment schedule."""

    # Validate inputs before performing any calculations.
    _validate_decimal(principal, "Principal")
    _validate_decimal(annual_interest_rate, "Interest rate")

    if isinstance(tenure_months, bool) or not isinstance(tenure_months, int):
        raise TypeError("Tenure must be an integer.")

    if principal <= 0:
        raise ValueError("Principal must be greater than zero.")

    if annual_interest_rate < 0:
        raise ValueError("Interest rate cannot be negative.")

    if tenure_months <= 0:
        raise ValueError("Tenure must be greater than zero.")

    schedule_principal = principal.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )

    emi = calculate_emi(
        schedule_principal,
        annual_interest_rate,
        tenure_months,
    )

    monthly_rate = annual_interest_rate / Decimal("1200")
    balance = schedule_principal
    schedule = []

    for month in range(1, tenure_months + 1):
        opening_balance = balance

        interest = (
            opening_balance * monthly_rate
        ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        if month == tenure_months:
            payment = opening_balance + interest
        else:
            payment = emi

        principal_repaid = payment - interest
        closing_balance = opening_balance - principal_repaid

        balance = max(closing_balance, Decimal("0.00"))

        schedule.append(
            AmortizationRow(
                month=month,
                opening_balance=opening_balance,
                emi=payment,
                interest=interest,
                principal=principal_repaid,
                closing_balance=balance,
            )
        )

    return schedule
