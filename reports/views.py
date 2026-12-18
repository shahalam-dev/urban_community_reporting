from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import ReportForm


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