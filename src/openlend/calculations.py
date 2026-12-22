"""Core lending calculations."""

from decimal import Decimal


def calculate_emi(
    principal: Decimal,
    annual_interest_rate: Decimal,
    tenure_months: int,
) -> Decimal:
    """Calculate monthly EMI for a reducing-balance loan."""

    if principal <= 0:
        raise ValueError("Principal must be greater than zero.")

    if annual_interest_rate < 0:
        raise ValueError("Interest rate cannot be negative.")

    if tenure_months <= 0:
        raise ValueError("Tenure must be greater than zero.")

    monthly_rate = annual_interest_rate / Decimal("1200")

    if monthly_rate == 0:
        return (principal / tenure_months).quantize(
            Decimal("0.01")
        )

    factor = (Decimal("1") + monthly_rate) ** tenure_months

    emi = principal * monthly_rate * factor / (factor - 1)

    return emi.quantize(Decimal("0.01"))
