from django.contrib import admin

from .models import Report


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "status", "reporter", "created_at")
    list_filter = ("category", "status")
    search_fields = ("title", "location")