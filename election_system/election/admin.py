from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import (
    AdminProfile,
    CitizenProfile,
    CustomUser,
    Election,
    ElectionObserverProfile,
    ElectionUpdate,
    IssueReport,
    ObserverNote,
)


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = (
        "username",
        "email",
        "first_name",
        "last_name",
        "role",
        "is_active_now",
        "is_staff",
    )
    list_filter = ("role", "is_staff", "is_superuser", "is_active_now")
    fieldsets = UserAdmin.fieldsets + (
        ("Platform Access", {"fields": ("role", "is_active_now")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Platform Access", {"fields": ("role",)}),
    )


@admin.register(Election)
class ElectionAdmin(admin.ModelAdmin):
    list_display = ("title", "constituency", "polling_date", "status")
    list_filter = ("status", "polling_date")
    search_fields = ("title", "constituency")


@admin.register(ElectionUpdate)
class ElectionUpdateAdmin(admin.ModelAdmin):
    list_display = ("title", "election", "posted_by", "published_at")
    list_filter = ("election", "published_at")
    search_fields = ("title", "content")


@admin.register(IssueReport)
class IssueReportAdmin(admin.ModelAdmin):
    list_display = ("election", "reported_by", "category", "priority", "status", "created_at")
    list_filter = ("status", "priority", "category")
    search_fields = ("location", "description", "reported_by__username")


@admin.register(ObserverNote)
class ObserverNoteAdmin(admin.ModelAdmin):
    list_display = ("election", "observer", "polling_station", "severity", "created_at")
    list_filter = ("severity", "election")
    search_fields = ("polling_station", "summary", "details")


@admin.register(AdminProfile)
class AdminProfileAdmin(admin.ModelAdmin):
    list_display = ("username", "first_name", "last_name", "email", "created_at")
    search_fields = ("username", "first_name", "last_name", "email")


@admin.register(CitizenProfile)
class CitizenProfileAdmin(admin.ModelAdmin):
    list_display = ("username", "first_name", "last_name", "email", "created_at")
    search_fields = ("username", "first_name", "last_name", "email")


@admin.register(ElectionObserverProfile)
class ElectionObserverProfileAdmin(admin.ModelAdmin):
    list_display = ("username", "first_name", "last_name", "email", "created_at")
    search_fields = ("username", "first_name", "last_name", "email")
