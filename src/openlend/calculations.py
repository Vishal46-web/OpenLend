"""Core lending calculations."""

from decimal import Decimal, ROUND_HALF_UP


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
def test_emi_positive_interest():
    result = calculate_emi(
        Decimal("1000000"),
        Decimal("9"),
        120,
    )
    assert result == Decimal("12668.02")


def test_emi_rejects_negative_interest():
    with pytest.raises(ValueError):
        calculate_emi(
            Decimal("100000"),
            Decimal("-1"),
            12,
        )


def test_emi_rejects_invalid_tenure():
    with pytest.raises(ValueError):
        calculate_emi(
            Decimal("100000"),
            Decimal("9"),
            0,
        )