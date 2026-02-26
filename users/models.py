from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """
    Custom User model extending Django's AbstractUser.
    Supports instructor/student roles and allows future extensibility.
    """

    is_instructor = models.BooleanField(
        default=False, help_text="Is this user an instructor?"
    )
    is_student = models.BooleanField(default=True, help_text="Is this user a student?")
    email_verified = models.BooleanField(
        default=True, help_text="Has this user verified their email address?"
    )
    bio = models.TextField(blank=True, null=True, help_text="User biography")
    profile_picture = models.ImageField(
        upload_to="profile_pictures/", blank=True, null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self):
        return self.get_full_name() or self.username
