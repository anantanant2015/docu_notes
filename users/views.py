"""
User authentication and profile management views.
"""

from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from .forms import UserRegistrationForm, UserLoginForm, UserProfileForm


def register_view(request):
    """
    User registration view.
    """
    if request.user.is_authenticated:
        return redirect("core:index")

    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(
                request, f"Welcome {user.username}! Your account has been created."
            )
            return redirect("core:index")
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

