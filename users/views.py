"""
User authentication and profile management views.
"""

from django.conf import settings
from django.contrib.auth import get_user_model
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.core.mail import send_mail
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from .forms import (
    UserRegistrationForm,
    UserLoginForm,
    UserProfileForm,
    ResendVerificationForm,
)

User = get_user_model()


def _send_verification_email(request, user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    verification_url = request.build_absolute_uri(
        reverse("users:verify_email", kwargs={"uidb64": uid, "token": token})
    )
    subject = "Verify your DocuNotes account"
    message = (
        f"Hi {user.username},\n\n"
        "Thanks for registering with DocuNotes. "
        "Please verify your email by clicking the link below:\n\n"
        f"{verification_url}\n\n"
        "If you did not create this account, you can ignore this email."
    )
    send_mail(
        subject=subject,
        message=message,
        from_email=getattr(settings, "DEFAULT_FROM_EMAIL", "noreply@docunotes.local"),
        recipient_list=[user.email],
        fail_silently=False,
    )


def register_view(request):
    """
    User registration view.
    """
    if request.user.is_authenticated:
        return redirect("core:index")

    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False
            user.email_verified = False
            user.save()
            _send_verification_email(request, user)
            request.session["pending_verification_email"] = user.email
            messages.success(
                request,
                "Account created successfully. Please check your email to verify your account.",
            )
            return redirect("users:verification_sent")
    else:
        form = UserRegistrationForm()

    return render(request, "users/register.html", {"form": form})


def login_view(request):
    """
    User login view.
    """
    if request.user.is_authenticated:
        return redirect("core:index")

    if request.method == "POST":
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {user.username}!")
                # Redirect to next parameter or default to index
                next_url = request.GET.get("next", "core:index")
                return redirect(next_url)
        else:
            username = request.POST.get("username", "").strip()
            password = request.POST.get("password", "")
            if username and password:
                maybe_user = User.objects.filter(username=username).first()
                if maybe_user and maybe_user.check_password(password) and not maybe_user.is_active:
                    messages.warning(
                        request,
                        "Your account is not active yet. Please verify your email before signing in.",
                    )
    else:
        form = UserLoginForm()

    return render(request, "users/login.html", {"form": form})


def logout_view(request):
    """
    User logout view.
    """
    if request.method == "POST":
        logout(request)
        messages.info(request, "You have been logged out successfully.")
        return redirect("users:login")
    return redirect("core:index")


@login_required
def profile_view(request):
    """
    User profile view and edit functionality.
    """
    if request.method == "POST":
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated successfully!")
            return redirect("users:profile")
    else:
        form = UserProfileForm(instance=request.user)

    context = {
        "form": form,
        "user": request.user,
    }
    return render(request, "users/profile.html", context)


def verify_email_view(request, uidb64, token):
    """
    Verify user email using signed token link.
    """
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user and default_token_generator.check_token(user, token):
        if not user.email_verified:
            user.email_verified = True
            user.is_active = True
            user.save(update_fields=["email_verified", "is_active"])
        messages.success(request, "Email verified successfully. You can now sign in.")
        return redirect("users:login")

    messages.error(
        request,
        "This verification link is invalid or has expired. Request a new verification email.",
    )
    return redirect("users:resend_verification")


def verification_sent_view(request):
    """
    Inform users that a verification email has been sent.
    """
    pending_email = request.session.get("pending_verification_email", "")
    form = ResendVerificationForm(initial={"email": pending_email})
    return render(request, "users/verification_sent.html", {"form": form, "pending_email": pending_email})


def resend_verification_view(request):
    """
    Resend verification email for non-verified users.
    """
    if request.method == "POST":
        form = ResendVerificationForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"]
            user = User.objects.filter(email=email).first()
            if user and not user.email_verified:
                _send_verification_email(request, user)
            messages.info(
                request,
                "If an unverified account exists with that email, a new verification link has been sent.",
            )
            return redirect("users:verification_sent")
    else:
        form = ResendVerificationForm(initial={"email": request.session.get("pending_verification_email", "")})

    return render(request, "users/verification_sent.html", {"form": form, "pending_email": ""})

