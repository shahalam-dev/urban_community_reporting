from django.conf import settings
from django.db import models


class Report(models.Model):
    class Category(models.TextChoices):
        UNSAFE_SPACE = "unsafe", "Unsafe public space"
        WASTE = "waste", "Waste problem"
        ACCESSIBILITY = "access", "Accessibility barrier"

    class Status(models.TextChoices):
        NEW = "new", "New"
        IN_PROGRESS = "in_progress", "In progress"
        RESOLVED = "resolved", "Resolved"

    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=Category.choices)
    location = models.CharField(max_length=255)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    photo = models.ImageField(upload_to="reports/", null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW)
    reporter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    supporters = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="supported_reports", blank=True)
    def __str__(self):
        return str(self.title)