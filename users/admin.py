from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
    """Admin for CustomUser model"""

    list_display = (
        "username",
        "email",
        "email_verified",
        "first_name",
        "last_name",
        "is_instructor",
        "is_student",
        "is_staff",
        "is_active",
    )
    list_filter = (
        "email_verified",
        "is_instructor",
        "is_student",
        "is_staff",
        "is_active",
        "created_at",
        "updated_at",
    )
    search_fields = ("username", "email", "first_name", "last_name")
    ordering = ("-created_at",)

    fieldsets = (
        (None, {"fields": ("username", "password")}),
        (
            "Personal info",
            {"fields": ("first_name", "last_name", "email", "email_verified", "bio")},
        ),
        ("Roles", {"fields": ("is_instructor", "is_student"), "classes": ("wide",)}),
        ("Profile", {"fields": ("profile_picture",), "classes": ("wide",)}),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
                "classes": ("collapse",),
            },
        ),
        (
            "Important dates",
            {
                "fields": ("last_login", "date_joined", "created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("username", "email", "password1", "password2"),
            },
        ),
        ("Roles", {"fields": ("is_instructor", "is_student")}),
    )

    readonly_fields = ("created_at", "updated_at", "last_login", "date_joined")
