from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import (
    CollegeUser,
    Course,
    StaffProfile,
    StudentProfile,
    Subject,
    Attendance,
    LeaveApplication,
    Result,
    Feedback,
)


@admin.register(CollegeUser)
class CollegeUserAdmin(UserAdmin):

    fieldsets = UserAdmin.fieldsets + (
        ("College Role", {"fields": ("role",)}),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ("College Role", {"fields": ("role",)}),
    )

    list_display = (
        "username",
        "email",
        "first_name",
        "last_name",
        "role",
        "is_active",
    )

    list_filter = ("role", "is_active", "is_staff")


admin.site.register([
    Course,
    StaffProfile,
    StudentProfile,
    Subject,
    Attendance,
    LeaveApplication,
    Result,
    Feedback,
])
