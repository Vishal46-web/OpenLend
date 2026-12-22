"""Basic borrower eligibility calculations."""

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