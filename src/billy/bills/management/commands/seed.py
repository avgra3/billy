from datetime import datetime

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from billy.bills.models import Bill, Carrier, Product
from billy.bills.tests.constants import (
    ANCILLARY_FEES,
    CARRIER_ACCOUNT_NUMBER,
    CARRIER_NAME,
    CHARGE_AMOUNT,
    CREDIT,
    DATE_BILLED,
    DUE_DATE,
    PRODUCT_NAME,
    TAXES,
)

User = get_user_model()


class Command(BaseCommand):
    help = "Seeds the database with data"

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write("Inserting data to database...")

        # Generic local dev superuser if not exists
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@example.com", "admin")
            self.stdout.write(self.style.SUCCESS("Created superuser: admin/admin"))

        # Seed relational models idempotently
        carrier, _ = Carrier.objects.get_or_create(
            carrier_name=CARRIER_NAME, carrier_account_number=CARRIER_ACCOUNT_NUMBER
        )
        product, _ = Product.objects.get_or_create(product_name=PRODUCT_NAME)
        Bill.objects.get_or_create(
            id=1001,
            defaults={
                "carrier": carrier,
                "product": product,
                "date_billed": datetime.strptime(DATE_BILLED, "%Y-%m-%d"),
                "due_date": datetime.strptime(DUE_DATE, "%Y-%m-%d"),
                "charge_amount": CHARGE_AMOUNT,
                "ancillary_fees": ANCILLARY_FEES,
                "taxes": TAXES,
                "credit": CREDIT,
            },
        )
        self.stdout.write(self.style.SUCCESS("Database seeding complete!"))
