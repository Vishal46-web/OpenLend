
"""Tests for configurable lending products and eligibility."""

from decimal import Decimal

import pytest

from openlend.products import (
    LoanProduct,
    calculate_product_eligibility,
)


@pytest.fixture
def home_loan():
    return LoanProduct(
        product_code="HL001",
        product_name="Home Loan",
        minimum_loan_amount=Decimal("500000"),
        maximum_loan_amount=Decimal("10000000"),
        minimum_interest_rate=Decimal("7"),
        maximum_interest_rate=Decimal("12"),
        minimum_tenure_months=12,
        maximum_tenure_months=360,
        maximum_foir_percent=Decimal("60"),
    )


def test_product_creation(home_loan):
    assert home_loan.product_code == "HL001"
    assert home_loan.product_name == "Home Loan"


def test_valid_loan_request(home_loan):
    home_loan.validate_loan_request(Decimal("5000000"), Decimal("9"), 240)


def test_minimum_loan_amount(home_loan):
    home_loan.validate_loan_request(Decimal("500000"), Decimal("9"), 120)


def test_maximum_loan_amount(home_loan):
    home_loan.validate_loan_request(Decimal("10000000"), Decimal("9"), 240)


def test_loan_below_minimum_rejected(home_loan):
    with pytest.raises(ValueError):
        home_loan.validate_loan_request(Decimal("100000"), Decimal("9"), 120)


def test_loan_above_maximum_rejected(home_loan):
    with pytest.raises(ValueError):
        home_loan.validate_loan_request(Decimal("11000000"), Decimal("9"), 120)


def test_interest_below_minimum_rejected(home_loan):
    with pytest.raises(ValueError):
        home_loan.validate_loan_request(Decimal("500000"), Decimal("6"), 120)


def test_interest_above_maximum_rejected(home_loan):
    with pytest.raises(ValueError):
        home_loan.validate_loan_request(Decimal("500000"), Decimal("13"), 120)


def test_tenure_below_minimum_rejected(home_loan):
    with pytest.raises(ValueError):
        home_loan.validate_loan_request(Decimal("500000"), Decimal("9"), 6)


def test_tenure_above_maximum_rejected(home_loan):
    with pytest.raises(ValueError):
        home_loan.validate_loan_request(Decimal("500000"), Decimal("9"), 361)


def test_invalid_product_configuration():
    with pytest.raises(ValueError):
        LoanProduct(
            product_code="HL002",
            product_name="Invalid Product",
            minimum_loan_amount=Decimal("1000000"),
            maximum_loan_amount=Decimal("500000"),
            minimum_interest_rate=Decimal("7"),
            maximum_interest_rate=Decimal("12"),
            minimum_tenure_months=12,
            maximum_tenure_months=360,
            maximum_foir_percent=Decimal("60"),
        )


def test_invalid_foir_configuration():
    with pytest.raises(ValueError):
        LoanProduct(
            product_code="HL003",
            product_name="Invalid FOIR",
            minimum_loan_amount=Decimal("500000"),
            maximum_loan_amount=Decimal("10000000"),
            minimum_interest_rate=Decimal("7"),
            maximum_interest_rate=Decimal("12"),
            minimum_tenure_months=12,
            maximum_tenure_months=360,
            maximum_foir_percent=Decimal("110"),
        )


def test_invalid_decimal_input_rejected(home_loan):
    with pytest.raises(TypeError):
        home_loan.validate_loan_request(500000, Decimal("9"), 120)


def test_product_eligibility_calculation(home_loan):
    result = calculate_product_eligibility(
        home_loan,
        Decimal("100000"),
        Decimal("20000"),
        Decimal("9"),
        240,
    )

    assert result == Decimal("4445798.16")


def test_product_maximum_loan_limit_applied(home_loan):
    result = calculate_product_eligibility(
        home_loan,
        Decimal("300000"),
        Decimal("0"),
        Decimal("9"),
        240,
    )

    assert result == Decimal("10000000.00")


def test_product_minimum_loan_limit_applied(home_loan):
    result = calculate_product_eligibility(
        home_loan,
        Decimal("10000"),
        Decimal("0"),
        Decimal("9"),
        120,
    )

    assert result == Decimal("0.00")


def test_product_eligibility_rejects_invalid_interest(home_loan):
    with pytest.raises(ValueError):
        calculate_product_eligibility(
            home_loan,
            Decimal("100000"),
            Decimal("20000"),
            Decimal("15"),
            240,
        )


def test_product_eligibility_rejects_invalid_tenure(home_loan):
    with pytest.raises(ValueError):
        calculate_product_eligibility(
            home_loan,
            Decimal("100000"),
            Decimal("20000"),
            Decimal("9"),
            400,
        )


def test_product_eligibility_rejects_invalid_product():
    with pytest.raises(TypeError):
        calculate_product_eligibility(
            "Home Loan",
            Decimal("100000"),
            Decimal("20000"),
            Decimal("9"),
            240,
        )
