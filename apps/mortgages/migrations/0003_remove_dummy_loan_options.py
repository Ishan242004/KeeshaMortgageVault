from django.db import migrations

DUMMY_SLUGS = [
    'home-purchase-fixed-mortgage',
    'first-time-homebuyer-advantage',
    'smart-mortgage-refinance-plan',
    'home-equity-top-up-loan',
    'commercial-property-mortgage',
]


def remove_dummy_loan_options(apps, schema_editor):
    LoanOption = apps.get_model('mortgages', 'LoanOption')
    LoanOption.objects.filter(slug__in=DUMMY_SLUGS).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('mortgages', '0002_seed_loan_options'),
    ]

    operations = [
        migrations.RunPython(remove_dummy_loan_options, migrations.RunPython.noop),
    ]
