"""
URL configuration for users app.
"""

from django.urls import path
from . import views

app_name = "users"

urlpatterns = [
    path("register/", views.register_view, name="register"),
    path("verify/sent/", views.verification_sent_view, name="verification_sent"),
    path("verify/resend/", views.resend_verification_view, name="resend_verification"),
    path("verify/<uidb64>/<token>/", views.verify_email_view, name="verify_email"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("profile/", views.profile_view, name="profile"),
]
