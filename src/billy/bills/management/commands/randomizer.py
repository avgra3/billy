import random
from datetime import date, timedelta
from typing import TypedDict

from billy.bills.models import Bill, Carrier, Product


class CarrierType(TypedDict):
    carrier_names: str
    carrier_account_numbers: str


def generate_carriers_info() -> list[CarrierType]:
    carrier_names = ["Electric", "Rent", "Internet"]
    carrier_account_numbers = ["E00123", "12380RENT", "ISP22-341"]
    out: list[CarrierType] = []
    for i, n in enumerate(carrier_names):
        out.append(
            {
                "carrier_names": n,
                "carrier_account_numbers": carrier_account_numbers[i],
            }
        )
    return out


class ProductType(TypedDict):
    product_name: str


def generate_products_info() -> list[ProductType]:
    product_names = ["Electricity", "Big-Apartment-Company Co.", "ISP Giant"]
    return [{"product_name": v} for v in product_names]


def get_random_date(start: date, end: date) -> date:
    days = (end - start).days
    return start + timedelta(days=random.randint(0, days))


def get_all_dates_between(
    start: date, end: date, allow_none: bool = False
) -> list[date | None]:
    all_days: list[date | None] = [
        start + timedelta(days=i) for i in range((end - start).days + 1)
    ]
    if allow_none:
        all_days.append(None)
    return all_days


class BillType(TypedDict):
    date_billed: date
    due_date: date
    paid_date: date | None
    charges: float
    ancillary_fees: float
    taxes: float
    credits: float
    carrier: CarrierType
    product: ProductType


def generate_bill_info(
    carriers: list[CarrierType], products: list[ProductType]
) -> list[BillType]:
    MAX_ITEMS: int = 20
    START_DATE: date = date(2020, 1, 1)
    END_DATE: date = date(2026, 12, 31)
    MIN_FLOAT: float = -100.00
    MAX_FLOAT: float = 1_000_000.00

    out: list[BillType] = []
    for _ in range(MAX_ITEMS):
        out.append(
            {
                "date_billed": get_random_date(START_DATE, END_DATE),
                "due_date": get_random_date(START_DATE, END_DATE),
                "paid_date": random.choice(
                    get_all_dates_between(START_DATE, END_DATE, True)
                ),
                "charges": round(random.uniform(MIN_FLOAT, MAX_FLOAT), 2),
                "ancillary_fees": round(random.uniform(MIN_FLOAT, MAX_FLOAT), 2),
                "taxes": round(random.uniform(MIN_FLOAT, MAX_FLOAT), 2),
                "credits": round(random.uniform(MIN_FLOAT, MAX_FLOAT), 2),
                "carrier": random.choice(carriers),
                "product": random.choice(products),
            }
        )
    return out
