
"""Borrower eligibility and lending calculations."""

from decimal import Decimal, ROUND_HALF_UP


def _validate_decimal(value: Decimal, name: str) -> None:
    if not isinstance(value, Decimal):
        raise TypeError(f"{name} must be a Decimal.")

    if not value.is_finite():
        raise ValueError(f"{name} must be a finite number.")


def calculate_foir(
    monthly_income: Decimal,
    monthly_obligations: Decimal,
) -> Decimal:
    """Calculate Fixed Obligation to Income Ratio as a percentage."""

    _validate_decimal(monthly_income, "Monthly income")
    _validate_decimal(monthly_obligations, "Monthly obligations")

    if monthly_income <= 0:
        raise ValueError("Monthly income must be greater than zero.")

    if monthly_obligations < 0:
        raise ValueError("Obligations cannot be negative.")

    result = monthly_obligations / monthly_income * Decimal("100")

    return result.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def calculate_ltv(
    loan_amount: Decimal,
    property_value: Decimal,
) -> Decimal:
    """Calculate Loan-to-Value ratio as a percentage."""

    _validate_decimal(loan_amount, "Loan amount")
    _validate_decimal(property_value, "Property value")

    if loan_amount < 0:
        raise ValueError("Loan amount cannot be negative.")

    if property_value <= 0:
        raise ValueError("Property value must be greater than zero.")

    result = loan_amount / property_value * Decimal("100")

    return result.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def calculate_max_eligible_loan_amount(
    monthly_income: Decimal,
    monthly_obligations: Decimal,
    maximum_foir_percent: Decimal,
    annual_interest_rate: Decimal,
    tenure_months: int,
) -> Decimal:
    """Estimate maximum loan principal from available EMI capacity."""

    _validate_decimal(monthly_income, "Monthly income")
    _validate_decimal(monthly_obligations, "Monthly obligations")
    _validate_decimal(maximum_foir_percent, "Maximum FOIR")
    _validate_decimal(annual_interest_rate, "Interest rate")

    if monthly_income <= 0:
        raise ValueError("Monthly income must be greater than zero.")

    if monthly_obligations < 0:
        raise ValueError("Monthly obligations cannot be negative.")

    if not Decimal("0") <= maximum_foir_percent <= Decimal("100"):
        raise ValueError("Maximum FOIR must be between 0 and 100.")

    if annual_interest_rate < 0:
        raise ValueError("Interest rate cannot be negative.")

    if isinstance(tenure_months, bool) or not isinstance(tenure_months, int):
        raise TypeError("Tenure must be an integer.")

    if tenure_months <= 0:
        raise ValueError("Tenure must be greater than zero.")

    permitted_obligations = (
        monthly_income * maximum_foir_percent / Decimal("100")
    )

    available_emi = permitted_obligations - monthly_obligations

    if available_emi <= 0:
        return Decimal("0.00")

    monthly_rate = annual_interest_rate / Decimal("1200")

    if monthly_rate == 0:
        eligible_amount = available_emi * tenure_months
    else:
        factor = (Decimal("1") + monthly_rate) ** tenure_months

        eligible_amount = (
            available_emi * (factor - Decimal("1"))
            / (monthly_rate * factor)
        )

    return eligible_amount.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )
