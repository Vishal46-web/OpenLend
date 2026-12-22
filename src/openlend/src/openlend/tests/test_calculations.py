from decimal import Decimal

import pytest

from openlend.calculations import calculate_emi
from openlend.eligibility import calculate_foir, calculate_ltv


def test_emi_zero_interest():
    result = calculate_emi(
        Decimal("120000"),
        Decimal("0"),
        12,
    )
    assert result == Decimal("10000.00")


def test_foir_calculation():
    result = calculate_foir(
        Decimal("100000"),
        Decimal("40000"),
    )
    assert result == Decimal("40.00")


def test_ltv_calculation():
    result = calculate_ltv(
        Decimal("7500000"),
        Decimal("10000000"),
    )
    assert result == Decimal("75.00")


def test_invalid_principal():
    with pytest.raises(ValueError):
        calculate_emi(
            Decimal("0"),
            Decimal("9"),
            240,
        )
