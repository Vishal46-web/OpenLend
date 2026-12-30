
"""Configurable lending products and product-based eligibility."""

from dataclasses import dataclass
from decimal import Decimal

from openlend.eligibility import calculate_max_eligible_loan_amount


def _validate_decimal(value: Decimal, name: str) -> None:
    if not isinstance(value, Decimal):
        raise TypeError(f"{name} must be a Decimal.")

    if not value.is_finite():
        raise ValueError(f"{name} must be finite.")


@dataclass(frozen=True)
class LoanProduct:
    """Configuration and permitted terms for a lending product."""

    product_code: str
    product_name: str
    minimum_loan_amount: Decimal
    maximum_loan_amount: Decimal
    minimum_interest_rate: Decimal
    maximum_interest_rate: Decimal
    minimum_tenure_months: int
    maximum_tenure_months: int
    maximum_foir_percent: Decimal

    def __post_init__(self):
        if not isinstance(self.product_code, str) or not self.product_code.strip():
            raise ValueError("Product code cannot be empty.")

        if not isinstance(self.product_name, str) or not self.product_name.strip():
            raise ValueError("Product name cannot be empty.")

        decimal_fields = (
            ("Minimum loan amount", self.minimum_loan_amount),
            ("Maximum loan amount", self.maximum_loan_amount),
            ("Minimum interest rate", self.minimum_interest_rate),
            ("Maximum interest rate", self.maximum_interest_rate),
            ("Maximum FOIR", self.maximum_foir_percent),
        )

        for name, value in decimal_fields:
            _validate_decimal(value, name)

        if self.minimum_loan_amount <= 0:
            raise ValueError("Minimum loan amount must be positive.")

        if self.maximum_loan_amount < self.minimum_loan_amount:
            raise ValueError("Maximum loan amount cannot be below minimum.")

        if self.minimum_interest_rate < 0:
            raise ValueError("Interest rate cannot be negative.")

        if self.maximum_interest_rate < self.minimum_interest_rate:
            raise ValueError("Maximum interest rate cannot be below minimum.")

        if (
            isinstance(self.minimum_tenure_months, bool)
            or not isinstance(self.minimum_tenure_months, int)
            or self.minimum_tenure_months <= 0
        ):
            raise ValueError("Minimum tenure must be a positive integer.")

        if (
            isinstance(self.maximum_tenure_months, bool)
            or not isinstance(self.maximum_tenure_months, int)
            or self.maximum_tenure_months < self.minimum_tenure_months
        ):
            raise ValueError("Maximum tenure must be at least minimum tenure.")

        if not Decimal("0") <= self.maximum_foir_percent <= Decimal("100"):
            raise ValueError("Maximum FOIR must be between 0 and 100.")

    def validate_loan_request(
        self,
        loan_amount: Decimal,
        annual_interest_rate: Decimal,
        tenure_months: int,
    ) -> None:
        """Validate requested loan terms against this product's configuration."""

        _validate_decimal(loan_amount, "Loan amount")
        _validate_decimal(annual_interest_rate, "Interest rate")

        if loan_amount < self.minimum_loan_amount:
            raise ValueError("Loan amount is below the product minimum.")

        if loan_amount > self.maximum_loan_amount:
            raise ValueError("Loan amount exceeds the product maximum.")

        if annual_interest_rate < self.minimum_interest_rate:
            raise ValueError("Interest rate is below the product minimum.")

        if annual_interest_rate > self.maximum_interest_rate:
            raise ValueError("Interest rate exceeds the product maximum.")

        if (
            isinstance(tenure_months, bool)
            or not isinstance(tenure_months, int)
        ):
            raise TypeError("Tenure must be an integer.")

        if not (
            self.minimum_tenure_months
            <= tenure_months
            <= self.maximum_tenure_months
        ):
            raise ValueError("Tenure is outside the permitted product range.")


def calculate_product_eligibility(
    product: LoanProduct,
    monthly_income: Decimal,
    monthly_obligations: Decimal,
    annual_interest_rate: Decimal,
    tenure_months: int,
) -> Decimal:
    """Calculate eligible loan amount subject to product limits."""

    if not isinstance(product, LoanProduct):
        raise TypeError("Product must be a LoanProduct instance.")

    # Validate the selected interest rate and tenure.
    product.validate_loan_request(
        product.minimum_loan_amount,
        annual_interest_rate,
        tenure_months,
    )

    income_based_amount = calculate_max_eligible_loan_amount(
        monthly_income=monthly_income,
        monthly_obligations=monthly_obligations,
        maximum_foir_percent=product.maximum_foir_percent,
        annual_interest_rate=annual_interest_rate,
        tenure_months=tenure_months,
    )

    # Apply the product's maximum permitted loan amount.
    eligible_amount = min(
        income_based_amount,
        product.maximum_loan_amount,
    )

    # Return zero if income-based eligibility is below the product minimum.
    if eligible_amount < product.minimum_loan_amount:
        return Decimal("0.00")

    return eligible_amount
