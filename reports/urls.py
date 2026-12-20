from django.urls import path

from . import views

urlpatterns = [
    path("report/new/", views.report_create, name="report_create"),
    path("accounts/signup/", views.signup, name="signup"),
    path("my-reports/", views.my_reports, name="my_reports"),
    path("staff/reports/", views.staff_reports, name="staff_reports"),
    path("staff/map/", views.staff_map, name="staff_map"),
    path("api/reports/", views.api_reports, name="api_reports"),
]