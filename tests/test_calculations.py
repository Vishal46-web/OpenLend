
"""Tests for OpenLend calculations."""

from decimal import Decimal

import pytest

from openlend.calculations import (
    calculate_emi,
    calculate_amortization_schedule,
)
from openlend.eligibility import calculate_foir, calculate_ltv


# EMI tests

def test_emi_zero_interest():
    assert calculate_emi(
        Decimal("120000"), Decimal("0"), 12
    ) == Decimal("10000.00")


def test_emi_positive_interest():
    assert calculate_emi(
        Decimal("1000000"), Decimal("9"), 120
    ) == Decimal("12667.58")


def test_invalid_principal():
    with pytest.raises(ValueError):
        calculate_emi(Decimal("0"), Decimal("9"), 240)


def test_emi_rejects_negative_interest():
    with pytest.raises(ValueError):
        calculate_emi(Decimal("100000"), Decimal("-1"), 12)


def test_emi_rejects_invalid_tenure():
    with pytest.raises(ValueError):
        calculate_emi(Decimal("100000"), Decimal("9"), 0)


# FOIR tests

def test_foir_calculation():
    assert calculate_foir(
        Decimal("100000"), Decimal("40000")
    ) == Decimal("40.00")


def test_foir_rejects_zero_income():
    with pytest.raises(ValueError):
        calculate_foir(Decimal("0"), Decimal("10000"))


# LTV tests

def test_ltv_calculation():
    assert calculate_ltv(
        Decimal("7500000"), Decimal("10000000")
    ) == Decimal("75.00")


def test_ltv_rejects_zero_property_value():
    with pytest.raises(ValueError):
        calculate_ltv(Decimal("500000"), Decimal("0"))


def test_ltv_can_exceed_100_percent():
    assert calculate_ltv(
        Decimal("1200000"), Decimal("1000000")
    ) == Decimal("120.00")


# Amortisation schedule tests

def test_amortization_schedule_has_correct_number_of_rows():
    schedule = calculate_amortization_schedule(
        Decimal("1000000"), Decimal("9"), 120
    )
    assert len(schedule) == 120


def test_amortization_first_month_interest():
    schedule = calculate_amortization_schedule(
        Decimal("1000000"), Decimal("9"), 120
    )
    assert schedule[0].interest == Decimal("7500.00")


def test_amortization_final_balance_is_zero():
    schedule = calculate_amortization_schedule(
        Decimal("1000000"), Decimal("9"), 120
    )
    assert schedule[-1].closing_balance == Decimal("0.00")


def test_amortization_principal_totals_equal_loan_amount():
    schedule = calculate_amortization_schedule(
        Decimal("1000000"), Decimal("9"), 120
    )
    total_principal = sum(row.principal for row in schedule)
    assert total_principal == Decimal("1000000.00")


def test_zero_interest_amortization():
    schedule = calculate_amortization_schedule(
        Decimal("120000"), Decimal("0"), 12
    )
    assert len(schedule) == 12
    assert schedule[0].interest == Decimal("0.00")
    assert schedule[-1].closing_balance == Decimal("0.00")
