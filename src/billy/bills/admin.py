from django import forms, http, shortcuts, urls
from django.contrib import admin, messages

from billy.bills.models import Bill, Carrier, Product


# Creates the CSV uploader
class CSVImportForm(forms.Form):
    csv_upload = forms.FileField()


# Create a filter for paid bills
class ProfileBill(admin.ModelAdmin):
    list_filter = ("paid_status", "paid_date", "due_date", "product_id", "carrier_id")

    def get_urls(self):
        available_paths = super().get_urls()
        new_urls = [
            urls.path("upload-csv/", self.upload_csv),
        ]
        return available_paths + new_urls

    def upload_csv(self, request):
        if request.method == "POST":
            csv_file = request.FILES["csv_upload"]
            if not csv_file.name.endswith(".csv"):
                messages.warning(
                    request,
                    "Incorrect file type was uploaded. Please use a CSV file **WITH** the '.csv' file extension",
                )
                return http.HttpResponseRedirect(request.path_info)
            file_data = csv_file.read().decode("utf-8")
            csv_data = file_data.split("\n")
            for line in csv_data:
                if line == "":
                    continue
                fields = line.split(",")
                created = Bill.objects.create(
                    carrier_id=Carrier.objects.get(carrier_id=fields[0]),
                    bill_date=fields[1],
                    due_date=fields[2],
                    product_id=Product.objects.get(product_id=fields[3]),
                    charge=fields[4],
                    anc_fees=fields[5],
                    taxes=fields[6],
                    credit=fields[7],
                )
                url = urls.reverse("admin:index")
                return http.HttpResponseRedirect(url)
            form = CSVImportForm()
            data = {"form": form}
            return shortcuts.render(request, "admin/csv_upload.html", data)


# Registers models here so we can view them on the admin site
admin.site.register(Carrier)
admin.site.register(Product)
admin.site.register(Bill, ProfileBill)
