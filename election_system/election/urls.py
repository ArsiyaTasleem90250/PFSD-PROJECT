from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("updates/", views.updates_list, name="updates"),
    path("issues/", views.issue_list, name="issues"),
    path("issues/report/", views.issue_report_create, name="issue_report"),
    path("observer-notes/new/", views.observer_note_create, name="observer_note_create"),
    path("analytics/", views.analytics_report, name="analytics"),
    path("report/", views.analytics_report, name="report"),
    path("login/", views.login_view, name="login"),
    path("signup/", views.signup_view, name="signup"),
    path("logout/", views.logout_view, name="logout"),
]
