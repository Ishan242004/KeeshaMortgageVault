from decimal import Decimal
from django.db import migrations


INITIAL_LOAN_OPTIONS = [
    {
        'slug': 'home-purchase-fixed-mortgage',
        'name': 'Home Purchase Fixed Mortgage',
        'category': 'home_purchase',
        'short_description': 'Predictable fixed monthly installments for purchasing your primary residential home.',
        'description': (
            'Designed for homebuyers seeking stable long-term monthly repayments without rate volatility. '
            'Includes flexible tenure options up to 30 years and transparent pre-approval review.'
        ),
        'interest_rate': Decimal('6.15'),
        'min_amount': Decimal('50000.00'),
        'max_amount': Decimal('2000000.00'),
        'min_tenure_years': 5,
        'max_tenure_years': 30,
        'processing_fee_percent': Decimal('0.50'),
        'eligibility_summary': 'Salaried or self-employed applicants aged 21-65 with steady documented income.',
        'required_documents_summary': 'Government ID, last 3 months salary slips or 2 years tax returns, 6 months bank statements, property sale agreement.',
        'is_featured': True,
        'is_active': True,
    },
    {
        'slug': 'first-time-homebuyer-advantage',
        'name': 'First-Time Homebuyer Advantage',
        'category': 'first_time_buyer',
        'short_description': 'Lower entry threshold and dedicated advisor guidance tailored for first-time buyers.',
        'description': (
            'Built specifically for individuals buying their very first residential property, featuring '
            'reduced processing fees, step-by-step document readiness checks, and guided consultation sessions.'
        ),
        'interest_rate': Decimal('5.85'),
        'min_amount': Decimal('30000.00'),
        'max_amount': Decimal('850000.00'),
        'min_tenure_years': 5,
        'max_tenure_years': 30,
        'processing_fee_percent': Decimal('0.25'),
        'eligibility_summary': 'First-time residential buyers with verified employment and clean credit history.',
        'required_documents_summary': 'Photo ID, address proof, income verification, 6 months bank statements, down payment proof.',
        'is_featured': True,
        'is_active': True,
    },
    {
        'slug': 'smart-mortgage-refinance-plan',
        'name': 'Smart Mortgage Refinance Plan',
        'category': 'refinance',
        'short_description': 'Lower your monthly EMI or shorten your loan term by refinancing an existing mortgage.',
        'description': (
            'Switch an existing high-interest property loan to a more competitive fixed rate. Ideal for '
            'homeowners looking to reduce total interest cost or consolidate property financing.'
        ),
        'interest_rate': Decimal('5.95'),
        'min_amount': Decimal('40000.00'),
        'max_amount': Decimal('1500000.00'),
        'min_tenure_years': 3,
        'max_tenure_years': 25,
        'processing_fee_percent': Decimal('0.40'),
        'eligibility_summary': 'Existing mortgage holders with at least 12 months of timely repayment history.',
        'required_documents_summary': 'ID proof, current loan statement, repayment track record, income proof, property title deed.',
        'is_featured': True,
        'is_active': True,
    },
    {
        'slug': 'home-equity-top-up-loan',
        'name': 'Home Equity & Renovation Loan',
        'category': 'home_equity',
        'short_description': 'Unlock home equity for major renovations, expansions, or planned household needs.',
        'description': (
            'Leverage the built-up equity in your existing residential property at mortgage-backed rates '
            'that are significantly lower than unsecured personal financing.'
        ),
        'interest_rate': Decimal('6.65'),
        'min_amount': Decimal('15000.00'),
        'max_amount': Decimal('500000.00'),
        'min_tenure_years': 2,
        'max_tenure_years': 15,
        'processing_fee_percent': Decimal('0.50'),
        'eligibility_summary': 'Property owners with sufficient equity cushion and verifiable repayment capacity.',
        'required_documents_summary': 'ID proof, property ownership records, valuation summary, income and bank statements.',
        'is_featured': False,
        'is_active': True,
    },
    {
        'slug': 'commercial-property-mortgage',
        'name': 'Commercial Property Mortgage',
        'category': 'commercial',
        'short_description': 'Structured financing for offices, retail spaces, and income-generating commercial assets.',
        'description': (
            'Tailored property financing for businesses and commercial investors acquiring or expanding '
            'workspace, retail storefronts, or commercial real estate.'
        ),
        'interest_rate': Decimal('7.25'),
        'min_amount': Decimal('100000.00'),
        'max_amount': Decimal('5000000.00'),
        'min_tenure_years': 5,
        'max_tenure_years': 20,
        'processing_fee_percent': Decimal('0.75'),
        'eligibility_summary': 'Registered businesses or commercial investors with 2+ years of financial statements.',
        'required_documents_summary': 'Business registration, 2 years audited financials/tax returns, bank statements, commercial property dossier.',
        'is_featured': False,
        'is_active': True,
    },
]


def seed_loan_options(apps, schema_editor):
    LoanOption = apps.get_model('mortgages', 'LoanOption')
    for item in INITIAL_LOAN_OPTIONS:
        LoanOption.objects.get_or_create(slug=item['slug'], defaults=item)


def unseed_loan_options(apps, schema_editor):
    LoanOption = apps.get_model('mortgages', 'LoanOption')
    slugs = [item['slug'] for item in INITIAL_LOAN_OPTIONS]
    LoanOption.objects.filter(slug__in=slugs).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('mortgages', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_loan_options, unseed_loan_options),
    ]
