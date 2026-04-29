from functools import wraps

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import redirect, render

from .forms import IssueReportForm, LoginForm, ObserverNoteForm, SignUpForm
from .models import CustomUser, Election, ElectionUpdate, IssueReport, ObserverNote


def build_metric_rows(records, choice_enum, total):
    choice_labels = dict(choice_enum.choices)
    rows = []
    for record in records:
        rows.append(
            {
                "label": choice_labels.get(record["key"], record["key"]),
                "count": record["count"],
                "percent": 0 if total == 0 else int((record["count"] / total) * 100),
            }
        )
    return rows


def role_required(*allowed_roles):
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapped_view(request, *args, **kwargs):
            if request.user.is_superuser or request.user.normalized_role in allowed_roles:
                return view_func(request, *args, **kwargs)

            messages.error(request, "You do not have access to that page.")
            return redirect("dashboard")

        return wrapped_view

    return decorator


def home(request):
    elections = Election.objects.order_by("polling_date", "title")[:3]
    updates = ElectionUpdate.objects.select_related("election", "posted_by")[:4]
    context = {
        "elections": elections,
        "updates": updates,
        "stats": {
            "elections": Election.objects.count(),
            "live_elections": Election.objects.filter(status=Election.Status.LIVE).count(),
            "issue_reports": IssueReport.objects.count(),
            "observer_notes": ObserverNote.objects.count(),
        },
    }
    return render(request, "home.html", context)


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = LoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        login(request, user)
        user.is_active_now = True
        user.save(update_fields=["is_active_now"])
        messages.success(request, f"Welcome back, {user.first_name or user.username}.")
        return redirect("dashboard")

    return render(request, "login.html", {"form": form})


def signup_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save(commit=False)
        user.is_active_now = True
        user.is_staff = user.role == CustomUser.Roles.ADMIN
        user.save()
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        messages.success(request, f"Welcome, {user.first_name or user.username}. Your account is ready.")
        return redirect("dashboard")

    return render(request, "signup.html", {"form": form})


def logout_view(request):
    if request.user.is_authenticated:
        request.user.is_active_now = False
        request.user.save(update_fields=["is_active_now"])

    logout(request)
    messages.info(request, "You have been signed out.")
    return redirect("home")


@login_required
def dashboard(request):
    total_reports = IssueReport.objects.count()
    report_status_records = (
        IssueReport.objects.values("status")
        .annotate(count=Count("id"))
        .order_by("-count")
    )

    if request.user.is_superuser or request.user.normalized_role == CustomUser.Roles.ADMIN:
        visible_reports = IssueReport.objects.select_related("election", "reported_by")[:6]
        visible_notes = ObserverNote.objects.select_related("election", "observer")[:5]
    elif request.user.normalized_role == CustomUser.Roles.OBSERVER:
        visible_reports = IssueReport.objects.select_related("election", "reported_by")[:6]
        visible_notes = ObserverNote.objects.select_related("election", "observer").filter(
            observer=request.user
        )[:5]
    else:
        visible_reports = IssueReport.objects.select_related("election", "reported_by").filter(
            reported_by=request.user
        )[:6]
        visible_notes = ObserverNote.objects.none()

    context = {
        "stats": {
            "elections": Election.objects.count(),
            "live_elections": Election.objects.filter(status=Election.Status.LIVE).count(),
            "issue_reports": total_reports,
            "resolved_reports": IssueReport.objects.filter(status=IssueReport.Status.RESOLVED).count(),
            "observer_notes": ObserverNote.objects.count(),
            "updates": ElectionUpdate.objects.count(),
        },
        "elections": Election.objects.order_by("polling_date", "title")[:5],
        "recent_updates": ElectionUpdate.objects.select_related("election", "posted_by")[:5],
        "visible_reports": visible_reports,
        "visible_notes": visible_notes,
        "status_breakdown": build_metric_rows(
            ({"key": row["status"], "count": row["count"]} for row in report_status_records),
            IssueReport.Status,
            total_reports,
        ),
    }
    return render(request, "dashboard.html", context)


def updates_list(request):
    updates = ElectionUpdate.objects.select_related("election", "posted_by")
    return render(request, "updates.html", {"updates": updates})


@login_required
def issue_list(request):
    reports = IssueReport.objects.select_related("election", "reported_by")
    if request.user.is_superuser or request.user.normalized_role in (
        CustomUser.Roles.ADMIN,
        CustomUser.Roles.OBSERVER,
    ):
        visible_reports = reports
    else:
        visible_reports = reports.filter(reported_by=request.user)

    return render(request, "issues.html", {"reports": visible_reports})


@role_required(CustomUser.Roles.CITIZEN, CustomUser.Roles.OBSERVER)
def issue_report_create(request):
    form = IssueReportForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        issue_report = form.save(commit=False)
        issue_report.reported_by = request.user
        issue_report.save()
        messages.success(request, "Issue submitted successfully. Our monitoring team has been alerted.")
        return redirect("issues")

    return render(request, "issue_form.html", {"form": form})


@role_required(CustomUser.Roles.OBSERVER)
def observer_note_create(request):
    form = ObserverNoteForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        observer_note = form.save(commit=False)
        observer_note.observer = request.user
        observer_note.save()
        messages.success(request, "Observer note submitted successfully.")
        return redirect("dashboard")

    return render(request, "observer_note_form.html", {"form": form})


@login_required
def analytics_report(request):
    total_reports = IssueReport.objects.count()
    total_notes = ObserverNote.objects.count()

    status_metrics = build_metric_rows(
        (
            {"key": row["status"], "count": row["count"]}
            for row in IssueReport.objects.values("status").annotate(count=Count("id")).order_by("-count")
        ),
        IssueReport.Status,
        total_reports,
    )
    category_metrics = build_metric_rows(
        (
            {"key": row["category"], "count": row["count"]}
            for row in IssueReport.objects.values("category").annotate(count=Count("id")).order_by("-count")
        ),
        IssueReport.Category,
        total_reports,
    )
    severity_metrics = build_metric_rows(
        (
            {"key": row["severity"], "count": row["count"]}
            for row in ObserverNote.objects.values("severity").annotate(count=Count("id")).order_by("-count")
        ),
        ObserverNote.Severity,
        total_notes,
    )

    context = {
        "total_reports": total_reports,
        "resolved_reports": IssueReport.objects.filter(status=IssueReport.Status.RESOLVED).count(),
        "open_reports": IssueReport.objects.exclude(status=IssueReport.Status.RESOLVED).count(),
        "total_notes": total_notes,
        "status_metrics": status_metrics,
        "category_metrics": category_metrics,
        "severity_metrics": severity_metrics,
    }
    return render(request, "report.html", context)
