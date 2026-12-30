
"""REST API for OpenLend lending calculations."""

from decimal import Decimal
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from openlend.calculations import (
    calculate_emi,
    calculate_amortization_schedule,
)
from openlend.eligibility import (
    calculate_foir,
    calculate_ltv,
    calculate_max_eligible_loan_amount,
)
from openlend.prepayment import simulate_part_prepayment
from openlend.products import LoanProduct, calculate_product_eligibility


app = FastAPI(
    title="OpenLend API",
    description=(
        "An open-source lending calculation API for EMI, "
        "amortisation, eligibility, FOIR, LTV and prepayment."
    ),
    version="0.1.0",
)


# -------------------------
# Request models
# -------------------------

class LoanCalculationRequest(BaseModel):
    principal: Decimal = Field(gt=0)
    annual_interest_rate: Decimal = Field(ge=0)
    tenure_months: int = Field(gt=0)


class FOIRRequest(BaseModel):
    monthly_income: Decimal = Field(gt=0)
    monthly_obligations: Decimal = Field(ge=0)


class LTVRequest(BaseModel):
    loan_amount: Decimal = Field(ge=0)
    property_value: Decimal = Field(gt=0)


class EligibilityRequest(BaseModel):
    monthly_income: Decimal = Field(gt=0)
    monthly_obligations: Decimal = Field(ge=0)
    maximum_foir_percent: Decimal = Field(ge=0, le=100)
    annual_interest_rate: Decimal = Field(ge=0)
    tenure_months: int = Field(gt=0)


class ProductConfiguration(BaseModel):
    product_code: str = Field(min_length=1)
    product_name: str = Field(min_length=1)
    minimum_loan_amount: Decimal = Field(gt=0)
    maximum_loan_amount: Decimal = Field(gt=0)
    minimum_interest_rate: Decimal = Field(ge=0)
    maximum_interest_rate: Decimal = Field(ge=0)
    minimum_tenure_months: int = Field(gt=0)
    maximum_tenure_months: int = Field(gt=0)
    maximum_foir_percent: Decimal = Field(ge=0, le=100)


class ProductEligibilityRequest(BaseModel):
    product: ProductConfiguration
    monthly_income: Decimal = Field(gt=0)
    monthly_obligations: Decimal = Field(ge=0)
    annual_interest_rate: Decimal = Field(ge=0)
    tenure_months: int = Field(gt=0)


class PrepaymentRequest(BaseModel):
    outstanding_balance: Decimal = Field(gt=0)
    annual_interest_rate: Decimal = Field(ge=0)
    remaining_tenure_months: int = Field(gt=0)
    prepayment_amount: Decimal = Field(gt=0)


# -------------------------
# Error handling
# -------------------------

def run_calculation(function: Any, *args: Any, **kwargs: Any) -> Any:
    """Convert calculation errors into clear API validation responses."""

    try:
        return function(*args, **kwargs)
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


# -------------------------
# API endpoints
# -------------------------

@app.get("/")
def home():
    return {
        "application": "OpenLend",
        "version": "0.1.0",
        "message": "Lending calculation API is running.",
        "documentation": "/docs",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/emi")
def calculate_emi_endpoint(request: LoanCalculationRequest):
    emi = run_calculation(
        calculate_emi,
        request.principal,
        request.annual_interest_rate,
        request.tenure_months,
    )

    return {"monthly_emi": emi}


@app.post("/amortization")
def amortization_endpoint(request: LoanCalculationRequest):
    schedule = run_calculation(
        calculate_amortization_schedule,
        request.principal,
        request.annual_interest_rate,
        request.tenure_months,
    )

    return {
        "number_of_installments": len(schedule),
        "schedule": [
            {
                "month": row.month,
                "opening_balance": row.opening_balance,
                "emi": row.emi,
                "interest": row.interest,
                "principal": row.principal,
                "closing_balance": row.closing_balance,
            }
            for row in schedule
        ],
    }


@app.post("/foir")
def foir_endpoint(request: FOIRRequest):
    result = run_calculation(
        calculate_foir,
        request.monthly_income,
        request.monthly_obligations,
    )

    return {"foir_percent": result}


@app.post("/ltv")
def ltv_endpoint(request: LTVRequest):
    result = run_calculation(
        calculate_ltv,
        request.loan_amount,
        request.property_value,
    )

    return {"ltv_percent": result}


@app.post("/eligibility")
def eligibility_endpoint(request: EligibilityRequest):
    result = run_calculation(
        calculate_max_eligible_loan_amount,
        request.monthly_income,
        request.monthly_obligations,
        request.maximum_foir_percent,
        request.annual_interest_rate,
        request.tenure_months,
    )

    return {"estimated_eligible_loan_amount": result}


@app.post("/product-eligibility")
def product_eligibility_endpoint(request: ProductEligibilityRequest):
    try:
        product = LoanProduct(**request.product.model_dump())

        result = calculate_product_eligibility(
            product=product,
            monthly_income=request.monthly_income,
            monthly_obligations=request.monthly_obligations,
            annual_interest_rate=request.annual_interest_rate,
            tenure_months=request.tenure_months,
        )
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return {
        "product_code": product.product_code,
        "product_name": product.product_name,
        "estimated_eligible_loan_amount": result,
    }


@app.post("/prepayment")
def prepayment_endpoint(request: PrepaymentRequest):
    result = run_calculation(
        simulate_part_prepayment,
        request.outstanding_balance,
        request.annual_interest_rate,
        request.remaining_tenure_months,
        request.prepayment_amount,
    )

    return {
        "outstanding_balance": result.outstanding_balance,
        "prepayment_amount": result.prepayment_amount,
        "original_emi": result.original_emi,
        "revised_emi": result.revised_emi,
        "original_tenure_months": result.original_tenure_months,
        "revised_tenure_months": result.revised_tenure_months,
        "original_total_interest": result.original_total_interest,
        "emi_reduction_total_interest": result.emi_reduction_total_interest,
        "tenure_reduction_total_interest": result.tenure_reduction_total_interest,
        "interest_saved_with_emi_reduction": (
            result.interest_saved_with_emi_reduction
        ),
        "interest_saved_with_tenure_reduction": (
            result.interest_saved_with_tenure_reduction
        ),
    }
