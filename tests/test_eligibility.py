
"""Tests for OpenLend borrower eligibility calculations."""

from decimal import Decimal

import pytest

from openlend.eligibility import (
    calculate_foir,
    calculate_ltv,
    calculate_max_eligible_loan_amount,
)


def test_eligible_loan_amount_with_positive_interest():
    result = calculate_max_eligible_loan_amount(
        Decimal("100000"),
        Decimal("20000"),
        Decimal("50"),
        Decimal("9"),
        240,
    )

    assert result == Decimal("3334348.62")


def test_eligible_loan_amount_with_zero_interest():
    result = calculate_max_eligible_loan_amount(
        Decimal("100000"),
        Decimal("20000"),
        Decimal("50"),
        Decimal("0"),
        12,
    )

    assert result == Decimal("360000.00")


def test_eligible_amount_is_zero_when_no_emi_capacity():
    result = calculate_max_eligible_loan_amount(
        Decimal("100000"),
        Decimal("50000"),
        Decimal("50"),
        Decimal("9"),
        240,
    )

    assert result == Decimal("0.00")


def test_eligible_amount_is_zero_when_obligations_exceed_limit():
    result = calculate_max_eligible_loan_amount(
        Decimal("100000"),
        Decimal("60000"),
        Decimal("50"),
        Decimal("9"),
        240,
    )

    assert result == Decimal("0.00")


def test_eligibility_rejects_zero_income():
    with pytest.raises(ValueError):
        calculate_max_eligible_loan_amount(
            Decimal("0"),
            Decimal("10000"),
            Decimal("50"),
            Decimal("9"),
            120,
        )


def test_eligibility_rejects_foir_above_100():
    with pytest.raises(ValueError):
        calculate_max_eligible_loan_amount(
            Decimal("100000"),
            Decimal("10000"),
            Decimal("110"),
            Decimal("9"),
            120,
        )


def test_eligibility_rejects_negative_interest():
    with pytest.raises(ValueError):
        calculate_max_eligible_loan_amount(
            Decimal("100000"),
            Decimal("10000"),
            Decimal("50"),
            Decimal("-1"),
            120,
        )


def test_eligibility_rejects_zero_tenure():
    with pytest.raises(ValueError):
        calculate_max_eligible_loan_amount(
            Decimal("100000"),
            Decimal("10000"),
            Decimal("50"),
            Decimal("9"),
            0,
        )


def test_foir_calculation():
    assert calculate_foir(
        Decimal("100000"),
        Decimal("40000"),
    ) == Decimal("40.00")


def test_ltv_calculation():
    assert calculate_ltv(
        Decimal("7500000"),
        Decimal("10000000"),
    ) == Decimal("75.00")
