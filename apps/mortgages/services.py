from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP


def _quantize(value: Decimal) -> Decimal:
    return value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)


@dataclass
class YearlyAmortizationRow:
    year: int
    principal_paid: Decimal
    interest_paid: Decimal
    ending_balance: Decimal


@dataclass
class EMIBreakdown:
    loan_amount: Decimal
    annual_interest_rate: Decimal
    tenure_years: int
    tenure_months: int
    monthly_emi: Decimal
    total_interest: Decimal
    total_payable: Decimal
    principal_percentage: Decimal
    interest_percentage: Decimal
    yearly_schedule: list[YearlyAmortizationRow]


def calculate_emi(
    loan_amount: Decimal | float | int,
    annual_interest_rate: Decimal | float | int,
    tenure_years: int,
) -> EMIBreakdown:
    """Compute monthly EMI, total interest, total payable, and yearly amortization summary."""
    principal = Decimal(str(loan_amount))
    rate = Decimal(str(annual_interest_rate))
    months = int(tenure_years) * 12

    if principal <= 0:
        raise ValueError('Loan amount must be positive.')
    if months <= 0:
        raise ValueError('Tenure must be at least 1 year.')
    if rate < 0:
        raise ValueError('Interest rate cannot be negative.')

    monthly_rate = rate / Decimal('1200')
    if monthly_rate == 0:
        raw_emi = principal / Decimal(months)
    else:
        factor = (Decimal('1') + monthly_rate) ** months
        raw_emi = principal * monthly_rate * factor / (factor - Decimal('1'))

    monthly_emi = _quantize(raw_emi)

    # Build exact month-by-month amortization aggregated by year for display
    balance = principal
    yearly_schedule: list[YearlyAmortizationRow] = []
    year_principal = Decimal('0.00')
    year_interest = Decimal('0.00')
    total_interest_acc = Decimal('0.00')

    for month_idx in range(1, months + 1):
        interest_for_month = _quantize(balance * monthly_rate) if monthly_rate > 0 else Decimal('0.00')
        if month_idx == months:
            principal_for_month = balance
        else:
            principal_for_month = min(balance, raw_emi - interest_for_month)
        principal_for_month = _quantize(principal_for_month)
        balance = max(Decimal('0.00'), _quantize(balance - principal_for_month))

        year_principal += principal_for_month
        year_interest += interest_for_month
        total_interest_acc += interest_for_month

        if month_idx % 12 == 0 or month_idx == months:
            year_num = (month_idx + 11) // 12
            yearly_schedule.append(
                YearlyAmortizationRow(
                    year=year_num,
                    principal_paid=_quantize(year_principal),
                    interest_paid=_quantize(year_interest),
                    ending_balance=balance,
                )
            )
            year_principal = Decimal('0.00')
            year_interest = Decimal('0.00')

    total_payable = _quantize(principal + total_interest_acc)
    total_interest = _quantize(total_interest_acc)
    principal_pct = _quantize((principal / total_payable) * Decimal('100')) if total_payable > 0 else Decimal('100.00')
    interest_pct = _quantize(Decimal('100.00') - principal_pct)

    return EMIBreakdown(
        loan_amount=_quantize(principal),
        annual_interest_rate=rate.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
        tenure_years=int(tenure_years),
        tenure_months=months,
        monthly_emi=monthly_emi,
        total_interest=total_interest,
        total_payable=total_payable,
        principal_percentage=principal_pct,
        interest_percentage=interest_pct,
        yearly_schedule=yearly_schedule,
    )
