from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import get_object_or_404
from django.shortcuts import redirect, render
from .models import Report
from .forms import ReportForm
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.http import JsonResponse
from django.contrib.auth.views import LoginView
from django.core.cache import cache
from django.utils import timezone
from datetime import timedelta

LOGIN_LIMIT = 5          # wrong passwords for one username from one device
LOGIN_IP_LIMIT = 20      # wrong passwords from one device (any username)
LOCK_SECONDS = 15 * 60   # lock time: 15 minutes
REPORT_LIMIT = 5         # reports per citizen per hour
SIGNUP_LIMIT = 5         # new accounts per device per hour


def client_ip(request):
    # PythonAnywhere puts the real visitor IP in X-Real-IP
    return request.META.get("HTTP_X_REAL_IP") or request.META.get("REMOTE_ADDR", "")


class SafeLoginView(LoginView):
    def post(self, request, *args, **kwargs):
        ip = client_ip(request)
        username = request.POST.get("username", "").strip().lower()
        user_key = f"login-fail:{ip}:{username}"
        ip_key = f"login-fail-ip:{ip}"
        if cache.get(user_key, 0) >= LOGIN_LIMIT or cache.get(ip_key, 0) >= LOGIN_IP_LIMIT:
            messages.error(request, "Too many failed login attempts. Please try again in 15 minutes.")
            return redirect("login")
        response = super().post(request, *args, **kwargs)
        if request.user.is_authenticated:
            cache.delete(user_key)
        else:
            cache.set(user_key, cache.get(user_key, 0) + 1, LOCK_SECONDS)
            cache.set(ip_key, cache.get(ip_key, 0) + 1, LOCK_SECONDS)
        return response

@login_required
def report_create(request):
    if request.method == "POST":
        one_hour_ago = timezone.now() - timedelta(hours=1)
        recent = Report.objects.filter(reporter=request.user, created_at__gte=one_hour_ago).count()
        if not request.user.is_staff and recent >= REPORT_LIMIT:
            messages.error(request, "You have sent too many reports in the last hour. Please try again later.")
            return redirect("report_create")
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
    ip_key = f"signup:{client_ip(request)}"
    if request.method == "POST":
        if cache.get(ip_key, 0) >= SIGNUP_LIMIT:
            messages.error(request, "Too many new accounts from this network. Please try again later.")
            return redirect("signup")
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            cache.set(ip_key, cache.get(ip_key, 0) + 1, 60 * 60)
            login(request, user)
            return redirect("report_create")
    else:
        form = UserCreationForm()
    return render(request, "registration/signup.html", {"form": form})


@login_required
def my_reports(request):
    reports = Report.objects.filter(reporter=request.user).order_by("-created_at")
    return render(request, "reports/my_reports.html", {"reports": reports})


@staff_member_required
def staff_reports(request):
    status_choices = Report._meta.get_field("status").choices
    category_choices = Report._meta.get_field("category").choices
    if request.method == "POST":
        report = get_object_or_404(Report, pk=request.POST.get("report_id"))
        new_status = request.POST.get("status")
        if new_status in dict(status_choices):
            report.status = new_status
            report.save()
            messages.success(request, f'Status of "{report.title}" updated.')
        return redirect("staff_reports")

    reports = Report.objects.select_related("reporter").order_by("-created_at")
    status_filter = request.GET.get("status", "")
    category_filter = request.GET.get("category", "")
    if status_filter:
        reports = reports.filter(status=status_filter)
    if category_filter:
        reports = reports.filter(category=category_filter)

    return render(
        request,
        "reports/staff_reports.html",
        {
            "reports": reports,
            "status_choices": status_choices,
            "category_choices": category_choices,
            "status_filter": status_filter,
            "category_filter": category_filter,
        },
    )


@staff_member_required
def staff_map(request):
    reports = Report.objects.exclude(latitude__isnull=True).exclude(longitude__isnull=True)
    points = [
        {
            "title": r.title,
            "lat": float(r.latitude),
            "lng": float(r.longitude),
            "status": r.status,
            "status_label": r.get_status_display(),
            "category": r.get_category_display(),
        }
        for r in reports
    ]
    return render(request, "reports/staff_map.html", {"points": points})


@staff_member_required
def api_reports(request):
    data = [
        {
            "id": r.id,
            "title": r.title,
            "category": r.category,
            "status": r.status,
            "location": r.location,
            "latitude": float(r.latitude) if r.latitude is not None else None,
            "longitude": float(r.longitude) if r.longitude is not None else None,
            "created_at": r.created_at.isoformat(),
        }
        for r in Report.objects.order_by("-created_at")
    ]
    return JsonResponse({"count": len(data), "reports": data})