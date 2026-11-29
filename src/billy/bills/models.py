from datetime import date
from typing import TYPE_CHECKING

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Carrier(models.Model):
    objects: models.Manager = models.Manager()

    id = models.AutoField(primary_key=True, editable=False)
    carrier_name = models.CharField(max_length=120)
    carrier_account_number = models.CharField(max_length=120)
    create_date = models.DateTimeField(auto_now=True)
    modified_data = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.carrier_name} - {self.carrier_account_number}"

    class Meta:
        ordering = ["carrier_name", "carrier_account_number"]


class Product(models.Model):
    objects: models.Manager = models.Manager()

    id = models.AutoField(primary_key=True, editable=False)
    product_name = models.CharField(max_length=120)
    create_date = models.DateTimeField(auto_now=True)
    modified_data = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.product_name}"

    class Meta:
        ordering = ["product_name"]


class Bill(models.Model):
    objects: models.Manager = models.Manager()

    id = models.IntegerField(
        primary_key=True,
        # validators=[MinValueValidator(1), MaxValueValidator(10000)],
        editable=False,
    )
    carrier = models.ForeignKey(
        Carrier, on_delete=models.CASCADE, verbose_name="Related Carrier"
    )
    date_billed = models.DateField(verbose_name="Billed Date")
    if TYPE_CHECKING:
        due_date: date
    else:
        due_date = models.DateField(verbose_name="Due Date")
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, verbose_name="Related Product"
    )
    charge_amount = models.DecimalField(max_digits=65, decimal_places=2)
    ancillary_fees = models.DecimalField(
        max_digits=65, decimal_places=2, verbose_name="Ancilliary Fees"
    )
    taxes = models.DecimalField(max_digits=65, decimal_places=2)
    credit = models.DecimalField(max_digits=65, decimal_places=2)
    total = models.GeneratedField(
        expression=models.F("charge_amount")
        + models.F("ancillary_fees")
        + models.F("taxes")
        - models.F("credit"),
        output_field=models.DecimalField(max_digits=65, decimal_places=2),
        db_persist=True,
    )
    notes = models.CharField(max_length=120, default="N/A", verbose_name="Notes")
    paid_date = models.DateField(verbose_name="Paid Date", null=True, default=None)
    paid_status = models.GeneratedField(
        expression=models.ExpressionWrapper(
            expression=models.Q(paid_date__isnull=False),
            output_field=models.BooleanField(),
        ),
        output_field=models.BooleanField(),
        db_persist=True,
    )
    create_date = models.DateTimeField(auto_now=True)
    modified_data = models.DateTimeField(auto_now_add=True)

    def dates(self):
        date = self.due_date.strftime("%b %y")
        return date

    def __str__(self):
        date = self.due_date.strftime("%b %y")
        carrier = (
            Carrier.objects.filter(id=self.carrier_id)
            .values("carrier_name", "carrier_account_number")
            .get()
        )

        return f"{carrier.get('carrier_name', '')} - {carrier.get('carrier_account_number', '')} - {date}"

    class Meta:
        ordering = ["due_date", "paid_date", "total"]
