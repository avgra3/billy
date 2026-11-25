from django.contrib.auth.decorators import login_required, permission_required
from django.urls import path

from billy.users import views

from .views import *

urlpatterns = [
    path("", views.register, name="register"),
]
