from datetime import datetime

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from billy.bills.management.commands.randomizer import (
    generate_bill_info,
    generate_carriers_info,
    generate_products_info,
)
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

        # Generate data
        carriers = generate_carriers_info()
        products = generate_products_info()
        bills = generate_bill_info(carriers=carriers, products=products)
        for i, bill in enumerate(bills):
            carrier, _ = Carrier.objects.get_or_create(
                carrier_name=bill["carrier"]["carrier_names"],
                carrier_account_number=bill["carrier"]["carrier_account_numbers"],
            )
            product, _ = Product.objects.get_or_create(
                product_name=bill["product"]["product_name"],
            )
            Bill.objects.get_or_create(
                id=i,
                defaults={
                    "carrier": carrier,
                    "product": product,
                    "date_billed": bill["date_billed"],
                    "due_date": bill["due_date"],
                    "charge_amount": bill["charges"],
                    "ancillary_fees": bill["ancillary_fees"],
                    "taxes": bill["taxes"],
                    "credit": bill["credits"],
                    "paid_date": bill["paid_date"],
                },
            )

        self.stdout.write(self.style.SUCCESS("Database seeding complete!"))
