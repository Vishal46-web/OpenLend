
# OpenLend

**An open-source lending calculation and decision-support toolkit for developers and fintech applications.**

OpenLend aims to provide reusable, transparent and testable financial calculations for lending applications.

The project focuses on calculation accuracy, input validation, explainable outputs and configurable lending assumptions.

## Current Features

### Loan Calculations
- EMI calculation using the reducing-balance method.
- Support for zero-interest loans.
- Input validation for loan amount, interest rate and tenure.
- Decimal-based financial calculations.

### Borrower Eligibility Metrics
- Fixed Obligation to Income Ratio (FOIR).
- Loan-to-Value Ratio (LTV).
- Validation of income, obligations and property value.

## Technology Stack

- Python
- Decimal arithmetic
- Pytest
- Git and GitHub

## Project Structure

```text
openlend/
├── src/
│   └── openlend/
│       ├── __init__.py
│       ├── calculations.py
│       └── eligibility.py
├── tests/
│   └── test_calculations.py
├── pyproject.toml
├── README.md
└── LICENSE
```

## Getting Started

Clone the repository:

```bash
git clone https://github.com/Vishal46-web/openlend.git
cd openlend
```

Install the project and development dependencies:

```bash
python -m pip install -e ".[dev]"
```

Run the tests:

```bash
python -m pytest
```

## Project Roadmap

- [x] Initial EMI calculation
- [x] FOIR calculation
- [x] LTV calculation
- [x] Initial automated tests
- [ ] Amortisation schedule
- [ ] Part-prepayment calculations
- [ ] Expanded validation and edge-case tests
- [ ] Configurable lending assumptions
- [ ] Loan eligibility estimation
- [ ] REST API integration
- [ ] Developer documentation and examples

## Important Disclaimer

OpenLend is a software development project intended for financial calculations and decision-support purposes.

Its calculations do not constitute credit approval, financial advice or a substitute for a lender's internal credit policy.

Eligibility assumptions must be configured according to the applicable lender, product and regulatory requirements.

## Contributing

Contributions, suggestions, bug reports and discussions are welcome.

Please open an issue before submitting major changes.

## Licence

This project is licensed under the MIT License.
