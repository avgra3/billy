from django import forms
from django.forms import ValidationError
from django.forms.widgets import DateInput

# Models created
from billy.bills.models import Bill, Carrier, Product


# create a ModelForm
class NewBillForm(forms.ModelForm):
    # specify the name of model to use
    class Meta:
        model = Bill
        fields = "__all__"
        widgets = {
            "dueDate": forms.DateInput(
                format=("%d/%m/%Y"),
                attrs={
                    "class": "form-control",
                    "placeholder": "Please select a date",
                    "type": "date",
                },
            ),
            "billDate": forms.DateInput(
                format=("%d/%m/%Y"),
                attrs={
                    "class": "form-control",
                    "placeholder": "Please select a date",
                    "type": "date",
                },
            ),
        }


class NewCarrierForm(forms.ModelForm):
    # specify the name of model to use
    class Meta:
        model = Carrier
        fields = "__all__"


class NewProductForm(forms.ModelForm):
    # specify the name of model to use
    class Meta:
        model = Product
        fields = "__all__"


class UpdateBillForm(forms.ModelForm):
    # specify the name of model to use
    class Meta:
        model = Bill
        fields = "__all__"
        widgets = {
            "paid_date": forms.DateInput(
                format=("%d/%m/%Y"),
                attrs={
                    "class": "form-control",
                    "placeholder": "Please select a date",
                    "type": "date",
                },
            ),
        }
