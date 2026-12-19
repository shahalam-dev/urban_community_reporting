from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from .models import Report
from .forms import ReportForm
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm

@login_required
def report_create(request):
    if request.method == "POST":
        form = ReportForm(request.POST, request.FILES)
        if form.is_valid():
            report = form.save(commit=False)
            report.reporter = request.user
            report.save()
            messages.success(request, "Thank you! Your report has been submitted.")
            return redirect("report_create")
    else:
        form = ReportForm()
    return render(request, "reports/report_form.html", {"form": form})


def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("report_create")
    else:
        form = UserCreationForm()
    return render(request, "registration/signup.html", {"form": form})


@login_required
def my_reports(request):
    reports = Report.objects.filter(reporter=request.user).order_by("-created_at")
    return render(request, "reports/my_reports.html", {"reports": reports})