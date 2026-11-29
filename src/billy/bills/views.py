from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.models import User
from django.core import serializers
from django.db.models import Avg, Case, Count, F, Func, Q, Sum, When
from django.db.models.functions import Extract, TruncMonth
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    FormView,
    ListView,
    UpdateView,
)

# Import users views
# from users import views as user_views
# Forms created
from billy.bills.forms import (
    NewBillForm,
    NewCarrierForm,
    NewProductForm,
    UpdateBillForm,
)

# Models created
from billy.bills.models import Bill, Carrier, Product


# Class to have output rounded, used for averages
class Round(Func):
    function = "ROUND"
    template = "%(function)s(%(expressions)s, 2)"


"""
# Class to have month-year
class MonthYear(Func):
    function1 = "MONTH"
    function2 = "YEAR"
    template = "%(function1)s(%(expressions)s) - %(function2)s(%(expressions)s)"
"""


# Homepage view.
def homepage(request):
    # Shows any unpaid bills:
    unpaid = (
        Bill.objects.all()
        .filter(paid_status=0)
        .values("id", "carrier_id", "total", "notes")
    )

    # Shows summed amount for total due
    unpaid_total = (
        Bill.objects.all().filter(paid_status=0).aggregate(grandTotal=Sum("total"))
    )
    # unpaid_total = 10
    # Show previous 5 bills
    paid = Bill.objects.all().order_by("-paid_date")[:5]

    # Group by, average each carrier type
    averages = (
        Bill.objects.select_related("carrier_id")
        .values("carrier_id")
        .annotate(
            avgCarrierAmount=Round(
                Avg(F("charge_amount") + F("ancillary_fees") + F("taxes"))
            )
        )
        .order_by("carrier_id")
        .values("carrier_id", "avgCarrierAmount")
    )

    carriers = (
        Carrier.objects.values("id", "carrier_name")
        .annotate(Carrier_id=F("id"))
        .values("Carrier_id", "carrier_name")
    )

    averages_dict = list(averages)
    carriers_dict = list(carriers)

    # Creates a list of dictionaries which combines the Averages and Carriers queries
    combined = []
    for i in range(len(averages_dict)):
        combined.append(averages_dict[i] | carriers_dict[i])
        print(combined)

    # Total average amount
    averages_total = (
        Bill.objects.values("carrier_id")
        .annotate(
            avgCarrierAmount=Round(
                Avg(F("charge_amount") + F("ancillary_fees") + F("taxes"))
            )
        )
        .aggregate(Sum("avgCarrierAmount"))
    )

    context = {
        "unpaid": unpaid,
        "paid": paid,
        "unpaid_total": unpaid_total,
        "averages": averages,
        "averages_total": averages_total,
        "combinedAvg": combined,
    }
    return render(request, "bills/home.html", context=context)


# Average bill view
def AverageBillPaidView(request):
    # Get the running average billed amount for all bills
    runningAvg = (
        Bill.objects.values("carrier_id")
        .annotate(
            avgCarrierAmount=Round(
                Avg(F("charge_amount") + F("ancillary_fees") + F("taxes"))
            )
        )
        .aggregate(totalavgCarrierAmount=Sum("avgCarrierAmount"))
    )

    # We want to get the average cost for each carrier/utility, by year and month
    monthlyAvg = (
        Bill.objects.select_related("related bill", "related carrier")
        .prefetch_related("related bill", "related carrier")
        .annotate(month=TruncMonth("due_date"))
        .values("month", "carrier_id")
        .annotate(
            avgCarrierAmount=Round(
                Avg(
                    F("charge_amount")
                    + F("credit")
                    + F("ancillary_fees")
                    + F("charge_amount")
                )
            )
        )
        .values("month", "avgCarrierAmount", "carrier_id")
        .order_by("month", "carrier_id")
    )

    carriers = (
        Carrier.objects.values("id", "carrier_name")
        .annotate(Carrier_ID=F("id"))
        .values("Carrier_ID", "carrier_name")
    )

    monthlyAvg_dict = list(monthlyAvg)
    carriers_dict = list(carriers)

    # Creates a list of dictionaries which combines the Averages and Carriers queries
    monthlyAvg = []
    for i in range(len(monthlyAvg_dict)):
        monthlyAvg.append(monthlyAvg_dict[i] | carriers_dict[i % len(carriers_dict)])

    # Combines the two items we want to show in view
    context = {"runningAvg": runningAvg, "monthlyAvg": monthlyAvg}

    return render(
        request=request, template_name="bills/bills_avg.html", context=context
    )


# Monthly Breakdown view
# Create a view that summarizes the bills table
def MonthlyBreakdownListView(request):
    # Will return a grouped breakdown for each month
    context = (
        Bill.objects.annotate(month=TruncMonth("paid_date"))
        .values("month")
        .annotate(sums=Sum("total"))
        .values("month", "sums")
        .order_by("month")
    )

    return render(
        request=request, template_name="bills/bills_mb.html", context={"mb": context}
    )


""" Adding New Bills, Carriers, Products, etc. """


class BillCreateView(LoginRequiredMixin, CreateView):
    form_class = NewBillForm
    template_name = "bills/bill_form.html"

    login_url = "/login/"
    redirect_field_name = "redirect_to"

    success_url = reverse_lazy("bills/home.html")

    def form_valid(self, form):
        return super().form_valid(form)


class CarrierCreateView(LoginRequiredMixin, CreateView):
    form_class = NewCarrierForm
    template_name = "bills/carrier_form.html"

    login_url = "/login/"
    redirect_field_name = "redirect_to"

    success_url = reverse_lazy("bills/home.html")

    def form_valid(self, form):
        return super().form_valid(form)


class ProductCreateView(LoginRequiredMixin, CreateView):
    form_class = NewProductForm
    template_name = "bills/product_form.html"

    login_url = "/login/"
    redirect_field_name = "redirect_to"

    success_url = reverse_lazy("bills/home.html")

    def form_valid(self, form):
        return super().form_valid(form)


""" Listing all available bills in order """


class BillListView(ListView):
    model = Bill
    # format: <app>/<model>_<viewtype>.html
    template_name = "bills/bills_paid_listview.html"
    context_object_name = "bills"
    ordering = ["-paid_date"]


""" Paying unpaid bills """


# LoginRequiredMixin,
class paidBillDetailView(DetailView):
    # login_url = "/login/"
    redirect_field_name = "redirect_to"

    model = Bill
    fields = "__all__"


class paidBillUpdateView(LoginRequiredMixin, UpdateView):
    form_class = UpdateBillForm
    template_name = "bills/bill_form.html"
    # login_url = "/login/"
    model = Bill
    success_url = reverse_lazy("bills/home.html")

    login_url = "/login/"
    redirect_field_name = "redirect_to"

    def form_valid(self, form):
        return super().form_valid(form)
