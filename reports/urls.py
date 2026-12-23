from django.urls import path
from django.views.generic import RedirectView
from . import views

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="report_create", permanent=False), name="home"),
    path("report/new/", views.report_create, name="report_create"),
    path("accounts/signup/", views.signup, name="signup"),
    path("my-reports/", views.my_reports, name="my_reports"),
    path("reports/", views.community_reports, name="community_reports"),
    path("reports/nearby/", views.nearby_reports, name="nearby_reports"),
    path("reports/<int:report_id>/support/", views.report_support, name="report_support"),
    path("staff/reports/", views.staff_reports, name="staff_reports"),
    path("staff/map/", views.staff_map, name="staff_map"),
    path("api/reports/", views.api_reports, name="api_reports"),
]
