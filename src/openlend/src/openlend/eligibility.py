"""Basic borrower eligibility calculations."""

from decimal import Decimal


def calculate_foir(
    monthly_income: Decimal,
    monthly_obligations: Decimal,
) -> Decimal:
    """Calculate Fixed Obligation to Income Ratio."""

    if monthly_income <= 0:
        raise ValueError("Monthly income must be greater than zero.")

    if monthly_obligations < 0:
        raise ValueError("Obligations cannot be negative.")

    return (
        monthly_obligations / monthly_income * Decimal("100")
    ).quantize(Decimal("0.01"))


def calculate_ltv(
    loan_amount: Decimal,
    property_value: Decimal,
) -> Decimal:
    """Calculate Loan-to-Value ratio."""

    if loan_amount < 0:
        raise ValueError("Loan amount cannot be negative.")

    if property_value <= 0:
        raise ValueError("Property value must be greater than zero.")

    return (
        loan_amount / property_value * Decimal("100")
    ).quantize(Decimal("0.01"))
