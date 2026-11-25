from django.contrib.auth.decorators import login_required, permission_required
from django.urls import path

from billy.bills import views

urlpatterns = [
    path("", views.homepage, name="bills/home.html"),
    path("avg/", views.AverageBillPaidView, name="bills_avg"),
    path("mb/", views.MonthlyBreakdownListView, name="bills_mb"),
    path("bills/", views.BillListView.as_view(), name="bills_paid"),
    path("bills/create/bill/", views.BillCreateView.as_view(), name="bills_create"),
    path(
        "bills/create/product/",
        views.ProductCreateView.as_view(),
        name="bills_create_product",
    ),
    path(
        "bills/create/carrier/",
        views.CarrierCreateView.as_view(),
        name="bills_create_carrier",
    ),
    # Testing bill views
    path(
        "bills/<int:pk>/", views.paidBillDetailView.as_view(), name="paid_bill_detail"
    ),
    path(
        "bills/<int:pk>/update/",
        views.paidBillUpdateView.as_view(),
        name="bill_paid_update",
    ),
]
