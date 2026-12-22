from decimal import Decimal

import pytest

from openlend.calculations import calculate_emi
from openlend.eligibility import calculate_foir, calculate_ltv


def test_emi_zero_interest():
    result = calculate_emi(Decimal("120000"), Decimal("0"), 12)
    assert result == Decimal("10000.00")


def test_foir_calculation():
    result = calculate_foir(Decimal("100000"), Decimal("40000"))
    assert result == Decimal("40.00")


def test_ltv_calculation():
    result = calculate_ltv(Decimal("7500000"), Decimal("10000000"))
    assert result == Decimal("75.00")


def test_invalid_principal():
    with pytest.raises(ValueError):
        calculate_emi(Decimal("0"), Decimal("9"), 240)


def test_emi_positive_interest():
    result = calculate_emi(Decimal("1000000"), Decimal("9"), 120)
    assert result == Decimal("12667.58")


def test_emi_rejects_negative_interest():
    with pytest.raises(ValueError):
        calculate_emi(Decimal("100000"), Decimal("-1"), 12)


def test_emi_rejects_invalid_tenure():
    with pytest.raises(ValueError):
        calculate_emi(Decimal("100000"), Decimal("9"), 0)


def test_foir_rejects_zero_income():
    with pytest.raises(ValueError):
        calculate_foir(Decimal("0"), Decimal("10000"))


def test_ltv_rejects_zero_property_value():
    with pytest.raises(ValueError):
        calculate_ltv(Decimal("500000"), Decimal("0"))


def test_ltv_can_exceed_100_percent():
    result = calculate_ltv(Decimal("1200000"), Decimal("1000000"))
    assert result == Decimal("120.00")