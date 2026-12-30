
from decimal import Decimal

from openlend.working_capital import (
    StockItem,
    DebtorItem,
    calculate_drawing_power,
)


def test_stock_ageing_excludes_old_stock():
    result = calculate_drawing_power(
        stock_value=1000000,
        creditors=100000,
        eligible_debtors=0,
        stock_advance_percent=75,
        debtor_advance_percent=50,
        stock_items=[
            StockItem("Fresh stock", Decimal("700000"), 30),
            StockItem("Old stock", Decimal("300000"), 120),
        ],
        stock_ageing_limit_days=90,
    )
    assert result.eligible_stock == Decimal("700000.00")
    assert result.ineligible_stock == Decimal("300000.00")
    assert result.net_stock == Decimal("600000.00")
    assert result.stock_drawing_power == Decimal("450000.00")


def test_stock_at_ageing_limit_remains_eligible():
    result = calculate_drawing_power(
        500000, 0, 0, 75, 50,
        stock_items=[StockItem("Stock", Decimal("500000"), 90)],
        stock_ageing_limit_days=90,
    )
    assert result.eligible_stock == Decimal("500000.00")


def test_ineligible_stock_flag_excludes_stock():
    result = calculate_drawing_power(
        500000, 0, 0, 75, 50,
        stock_items=[
            StockItem("Eligible", Decimal("300000"), 20, True),
            StockItem("Ineligible", Decimal("200000"), 20, False),
        ],
    )
    assert result.eligible_stock == Decimal("300000.00")
    assert result.ineligible_stock == Decimal("200000.00")


def test_debtor_ageing_excludes_overdue_receivables():
    result = calculate_drawing_power(
        0, 0, 1000000, 75, 50,
        debtor_items=[
            DebtorItem("Current debtor", Decimal("600000"), 45),
            DebtorItem("Old debtor", Decimal("400000"), 120),
        ],
        debtor_ageing_limit_days=90,
    )
    assert result.eligible_debtor_amount == Decimal("600000.00")
    assert result.ineligible_debtor_amount == Decimal("400000.00")
    assert result.debtor_drawing_power == Decimal("300000.00")


def test_debtor_ageing_limit_is_inclusive():
    result = calculate_drawing_power(
        0, 0, 100000, 75, 50,
        debtor_items=[DebtorItem("Debtor", Decimal("100000"), 90)],
        debtor_ageing_limit_days=90,
    )
    assert result.eligible_debtor_amount == Decimal("100000.00")


def test_creditors_reduce_eligible_stock_before_advance_rate():
    result = calculate_drawing_power(
        1000000, 200000, 0, 75, 50
    )
    assert result.net_stock == Decimal("800000.00")
    assert result.stock_drawing_power == Decimal("600000.00")


def test_creditors_cannot_make_net_stock_negative():
    result = calculate_drawing_power(
        100000, 200000, 0, 75, 50
    )
    assert result.net_stock == Decimal("0.00")
    assert result.stock_drawing_power == Decimal("0.00")


def test_margin_is_complement_of_advance_rate():
    result = calculate_drawing_power(
        100000, 0, 100000, 75, 50
    )
    assert result.stock_margin_percent == Decimal("25.00")
    assert result.debtor_margin_percent == Decimal("50.00")


def test_additional_ineligible_stock_is_excluded():
    result = calculate_drawing_power(
        1000000, 0, 0, 75, 50,
        additional_stock_ineligible=200000,
    )
    assert result.eligible_stock == Decimal("800000.00")
    assert result.ineligible_stock == Decimal("200000.00")


def test_additional_ineligible_debtors_are_reported():
    result = calculate_drawing_power(
        0, 0, 800000, 75, 50,
        additional_debtor_ineligible=200000,
    )
    assert result.eligible_debtor_amount == Decimal("800000.00")
    assert result.ineligible_debtor_amount == Decimal("200000.00")


def test_negative_ageing_limit_is_rejected():
    import pytest

    with pytest.raises(ValueError):
        calculate_drawing_power(
            100000, 0, 0, 75, 50,
            stock_ageing_limit_days=-1,
        )


def test_negative_item_age_is_rejected():
    import pytest

    with pytest.raises(ValueError):
        calculate_drawing_power(
            100000, 0, 0, 75, 50,
            stock_items=[StockItem("Invalid", Decimal("100000"), -1)],
        )
