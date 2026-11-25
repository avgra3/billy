from datetime import date, datetime

from django.test import TestCase
from django.urls import reverse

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


# Create your tests here.
class CarrierTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        # create test data once for the entire class
        cls.carrier = Carrier.objects.create(
            carrier_name=CARRIER_NAME,
            carrier_account_number=CARRIER_ACCOUNT_NUMBER,
        )

    def test_model_str(self):
        self.assertEqual(
            str(self.carrier),
            " - ".join([CARRIER_NAME, CARRIER_ACCOUNT_NUMBER]),
        )

    # def test_carrier_list_view(self):
    #     # self.client is built into TestCase to simulate HTTP requests
    #     response = self.client.get(reverse("carrier_list"))
    #     self.assertEqual(response.status_code, 200)
    #     self.assertContains(response, self.CARRIER_NAME)
    #     self.assertTemplateUsed(response, "bills/carrier_list.html")


class ProductTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.product = Product.objects.create(product_name=PRODUCT_NAME)

    def test_model_str(self):
        self.assertEqual(str(self.product), PRODUCT_NAME)


class BillTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.CARRIER: Carrier = Carrier.objects.create(
            carrier_name=CARRIER_NAME, carrier_account_number=CARRIER_ACCOUNT_NUMBER
        )
        cls.PRODUCT: Product = Product.objects.create(product_name=PRODUCT_NAME)

        cls.bill = Bill.objects.create(
            carrier_id=cls.CARRIER.id,
            product_id=cls.PRODUCT.id,
            date_billed=datetime.strptime(DATE_BILLED, "%Y-%m-%d"),
            due_date=datetime.strptime(DUE_DATE, "%Y-%m-%d"),
            charge_amount=CHARGE_AMOUNT,
            ancillary_fees=ANCILLARY_FEES,
            taxes=TAXES,
            credit=CREDIT,
        )

    def test_StringFormatCorrect(self):
        self.assertEqual(
            str(self.bill),
            f"{self.CARRIER} - {datetime.strftime(datetime.strptime(DATE_BILLED, '%Y-%m-%d'), '%b %y')}",
        )

    def test_TotalCorrect(self):
        self.assertEqual(
            self.bill.total,
            CHARGE_AMOUNT + ANCILLARY_FEES + TAXES - CREDIT,
        )

    def test_DateFunc(self):
        self.assertEqual(
            self.bill.dates(),
            datetime.strftime(datetime.strptime(DATE_BILLED, "%Y-%m-%d"), "%b %y"),
        )

    def test_PaidStatusNotPaid(self):
        self.assertFalse(self.bill.paid_status)

    def test_PaidStatusPaid(self):
        pass

    def test_DefaultNote(self):
        self.assertEqual(self.bill.notes, "N/A")
