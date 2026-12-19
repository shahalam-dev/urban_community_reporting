from django.urls import path

from . import views

urlpatterns = [
    path("report/new/", views.report_create, name="report_create"),
    path("accounts/signup/", views.signup, name="signup"),
]