
"""Tests for OpenLend part-prepayment calculations."""

from decimal import Decimal

import pytest

from openlend.prepayment import simulate_part_prepayment


def get_result():
    return simulate_part_prepayment(
        outstanding_balance=Decimal("800000"),
        annual_interest_rate=Decimal("9"),
        remaining_tenure_months=60,
        prepayment_amount=Decimal("100000"),
    )


def test_prepayment_reduces_outstanding_balance():
    result = get_result()

    assert result.outstanding_balance == Decimal("800000.00")
    assert result.prepayment_amount == Decimal("100000.00")


def test_prepayment_reduces_emi():
    result = get_result()

    assert result.revised_emi < result.original_emi


def test_emi_reduction_keeps_original_tenure():
    result = get_result()

    assert result.original_tenure_months == 60


def test_tenure_reduction_shortens_loan():
    result = get_result()

    assert result.revised_tenure_months < 60


def test_prepayment_saves_interest():
    result = get_result()

    assert result.interest_saved_with_emi_reduction > 0
    assert result.interest_saved_with_tenure_reduction > 0


def test_tenure_reduction_saves_more_interest():
    result = get_result()

    assert (
        result.interest_saved_with_tenure_reduction
        > result.interest_saved_with_emi_reduction
    )


def test_prepayment_cannot_equal_outstanding_balance():
    with pytest.raises(ValueError):
        simulate_part_prepayment(
            Decimal("800000"),
            Decimal("9"),
            60,
            Decimal("800000"),
        )


def test_prepayment_rejects_negative_amount():
    with pytest.raises(ValueError):
        simulate_part_prepayment(
            Decimal("800000"),
            Decimal("9"),
            60,
            Decimal("-10000"),
        )


def test_prepayment_rejects_negative_interest():
    with pytest.raises(ValueError):
        simulate_part_prepayment(
            Decimal("800000"),
            Decimal("-1"),
            60,
            Decimal("100000"),
        )


def test_prepayment_rejects_zero_tenure():
    with pytest.raises(ValueError):
        simulate_part_prepayment(
            Decimal("800000"),
            Decimal("9"),
            0,
            Decimal("100000"),
        )
