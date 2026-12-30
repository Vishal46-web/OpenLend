
"""Tests for the OpenLend REST API."""

from fastapi.testclient import TestClient

from openlend.api import app


client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["application"] == "OpenLend"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_emi_endpoint():
    response = client.post(
        "/emi",
        json={
            "principal": "1000000",
            "annual_interest_rate": "9",
            "tenure_months": 240,
        },
    )

    assert response.status_code == 200
    assert float(response.json()["monthly_emi"]) > 0


def test_amortization_endpoint():
    response = client.post(
        "/amortization",
        json={
            "principal": "100000",
            "annual_interest_rate": "9",
            "tenure_months": 12,
        },
    )

    assert response.status_code == 200
    data = response.json()

    assert data["number_of_installments"] == 12
    assert len(data["schedule"]) == 12
    assert float(data["schedule"][-1]["closing_balance"]) == 0


def test_foir_endpoint():
    response = client.post(
        "/foir",
        json={
            "monthly_income": "100000",
            "monthly_obligations": "40000",
        },
    )

    assert response.status_code == 200
    assert float(response.json()["foir_percent"]) == 40


def test_ltv_endpoint():
    response = client.post(
        "/ltv",
        json={
            "loan_amount": "7500000",
            "property_value": "10000000",
        },
    )

    assert response.status_code == 200
    assert float(response.json()["ltv_percent"]) == 75


def test_eligibility_endpoint():
    response = client.post(
        "/eligibility",
        json={
            "monthly_income": "100000",
            "monthly_obligations": "20000",
            "maximum_foir_percent": "60",
            "annual_interest_rate": "9",
            "tenure_months": 240,
        },
    )

    assert response.status_code == 200
    assert float(response.json()["estimated_eligible_loan_amount"]) > 0


def test_product_eligibility_endpoint():
    response = client.post(
        "/product-eligibility",
        json={
            "product": {
                "product_code": "HOME01",
                "product_name": "Home Loan",
                "minimum_loan_amount": "500000",
                "maximum_loan_amount": "10000000",
                "minimum_interest_rate": "8",
                "maximum_interest_rate": "12",
                "minimum_tenure_months": 12,
                "maximum_tenure_months": 360,
                "maximum_foir_percent": "60",
            },
            "monthly_income": "100000",
            "monthly_obligations": "20000",
            "annual_interest_rate": "9",
            "tenure_months": 240,
        },
    )

    assert response.status_code == 200
    data = response.json()

    assert data["product_code"] == "HOME01"
    assert float(data["estimated_eligible_loan_amount"]) > 0


def test_prepayment_endpoint():
    response = client.post(
        "/prepayment",
        json={
            "outstanding_balance": "1000000",
            "annual_interest_rate": "9",
            "remaining_tenure_months": 120,
            "prepayment_amount": "100000",
        },
    )

    assert response.status_code == 200
    data = response.json()

    assert float(data["revised_emi"]) > 0
    assert float(data["interest_saved_with_emi_reduction"]) > 0
    assert float(data["interest_saved_with_tenure_reduction"]) > 0


def test_emi_rejects_negative_principal():
    response = client.post(
        "/emi",
        json={
            "principal": "-100000",
            "annual_interest_rate": "9",
            "tenure_months": 120,
        },
    )

    assert response.status_code == 422


def test_foir_rejects_zero_income():
    response = client.post(
        "/foir",
        json={
            "monthly_income": "0",
            "monthly_obligations": "10000",
        },
    )

    assert response.status_code == 422


def test_product_eligibility_rejects_invalid_rate():
    response = client.post(
        "/product-eligibility",
        json={
            "product": {
                "product_code": "HOME01",
                "product_name": "Home Loan",
                "minimum_loan_amount": "500000",
                "maximum_loan_amount": "10000000",
                "minimum_interest_rate": "8",
                "maximum_interest_rate": "12",
                "minimum_tenure_months": 12,
                "maximum_tenure_months": 360,
                "maximum_foir_percent": "60",
            },
            "monthly_income": "100000",
            "monthly_obligations": "20000",
            "annual_interest_rate": "15",
            "tenure_months": 240,
        },
    )

    assert response.status_code == 422


# -------------------------
# Working capital API tests
# -------------------------


def test_working_capital_drawing_power_endpoint():
    response = client.post(
        "/working-capital/drawing-power",
        json={
            "stock_value": "10000000",
            "creditors": "2000000",
            "eligible_debtors": "4000000",
            "stock_advance_percent": "75",
            "debtor_advance_percent": "50",
            "outstanding_balance": "5000000",
        },
    )

    assert response.status_code == 200
    data = response.json()

    assert float(data["net_stock"]) == 8000000
    assert float(data["stock_drawing_power"]) == 6000000
    assert float(data["debtor_drawing_power"]) == 2000000
    assert float(data["total_drawing_power"]) == 8000000
    assert float(data["available_drawing_power"]) == 3000000
    assert float(data["excess_drawing"]) == 0


def test_working_capital_endpoint_detects_excess_drawing():
    response = client.post(
        "/working-capital/drawing-power",
        json={
            "stock_value": "1000000",
            "creditors": "200000",
            "eligible_debtors": "400000",
            "stock_advance_percent": "75",
            "debtor_advance_percent": "50",
            "outstanding_balance": "1500000",
        },
    )

    assert response.status_code == 200
    data = response.json()

    assert float(data["total_drawing_power"]) == 800000
    assert float(data["available_drawing_power"]) == 0
    assert float(data["excess_drawing"]) == 700000


def test_working_capital_endpoint_defaults_outstanding_to_zero():
    response = client.post(
        "/working-capital/drawing-power",
        json={
            "stock_value": "1000000",
            "creditors": "200000",
            "eligible_debtors": "400000",
            "stock_advance_percent": "75",
            "debtor_advance_percent": "50",
        },
    )

    assert response.status_code == 200
    data = response.json()

    assert float(data["outstanding_balance"]) == 0
    assert float(data["available_drawing_power"]) == 800000


def test_working_capital_endpoint_rejects_negative_stock():
    response = client.post(
        "/working-capital/drawing-power",
        json={
            "stock_value": "-1000000",
            "creditors": "200000",
            "eligible_debtors": "400000",
            "stock_advance_percent": "75",
            "debtor_advance_percent": "50",
        },
    )

    assert response.status_code == 422


def test_working_capital_endpoint_rejects_invalid_advance_percentage():
    response = client.post(
        "/working-capital/drawing-power",
        json={
            "stock_value": "1000000",
            "creditors": "200000",
            "eligible_debtors": "400000",
            "stock_advance_percent": "110",
            "debtor_advance_percent": "50",
        },
    )

    assert response.status_code == 422


def test_working_capital_endpoint_rejects_negative_outstanding():
    response = client.post(
        "/working-capital/drawing-power",
        json={
            "stock_value": "1000000",
            "creditors": "200000",
            "eligible_debtors": "400000",
            "stock_advance_percent": "75",
            "debtor_advance_percent": "50",
            "outstanding_balance": "-1000",
        },
    )

    assert response.status_code == 422
